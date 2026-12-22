#!/usr/bin/env python3
"""Local sample gate for synthetic code handoffs. Python standard library only."""

import argparse
from contextlib import contextmanager
import difflib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile

from client_policy import ClientRefused, reject_claude


ROOT = Path(tempfile.gettempdir()).resolve() / f'patch-handoff-{os.getuid()}'
SOURCE_SUFFIXES = {'.py', '.swift', '.js', '.ts'}
STARTUP = {'.agents', '.claude', '.codex', '.gemini', '.vscode', '.devcontainer'}
PROTECTED = {'package.json', 'package-lock.json', 'package.swift', 'package.resolved',
             'requirements.txt', 'pyproject.toml', 'uv.lock', 'cargo.toml', 'cargo.lock'}
CONFIG_NAMES = {'agents.md', 'claude.md', 'claude.local.md', 'gemini.md', '.mcp.json', '.envrc'}
SKIPPED_DIRS = {'build', 'dist', '__pycache__'}
UNAPPROVED = {'.git', 'node_modules', '.npmrc'}
LIMIT = 512_000
RULES = {
    'literal_credential': re.compile(r"""\b(?:api_?key|access_?token|password|client_?secret)\s*[:=]\s*["'][^"'\s]{16,}["']""", re.I),
    'private_key_marker': re.compile(r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----'),
    'network_or_capture': re.compile(r'https?://|\b(?:URLSession|URLRequest|pcap|tcpdump|mitmproxy|WebSocket|curl|wget)\b', re.I),
    'process_or_install': re.compile(r'\b(?:eval\s*\(|subprocess\.Popen|npm\s+install|pip3?\s+install|preinstall|postinstall)\b', re.I),
    'test_or_permission': re.compile(r'\b(?:XCTSkip|test\.skip|continue-on-error|danger-full-access|NSAllowsArbitraryLoads)\b', re.I),
}
MACH_NAMES = ('ReviewDemo.app', 'reviewed-helper')


class Refused(Exception):
    pass


def sha(body):
    return hashlib.sha256(body).hexdigest()


def seal(value):
    return sha(json.dumps(value, sort_keys=True).encode())


def read(path):
    return json.loads(path.read_bytes())


def save(path, value):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        json.dump(value, f, indent=2)
        f.write('\n')
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


@contextmanager
def operator_lock():
    ROOT.mkdir(mode=0o700, exist_ok=True)
    if ROOT.is_symlink() or ROOT.stat().st_uid != os.getuid() or ROOT.stat().st_mode & 0o077:
        raise Refused('Private receipt directory is unavailable.')
    fd = os.open(ROOT / 'lock', os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR, 0o600)
    with os.fdopen(fd, 'r+') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def file_body(path, limit=None):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise Refused('A regular file was required.')
        if limit is None:
            digest = hashlib.sha256()
            for block in iter(lambda: f.read(1 << 20), b''):
                digest.update(block)
            return digest.hexdigest()
        value = f.read(limit + 1)
        if len(value) > limit:
            raise Refused('Reviewed source exceeds the demonstration text limit.')
        return value


def inventory(root, *, candidate):
    files, coverage, flags = {}, {'scanned': [], 'hash_only': [], 'skipped': []}, []
    def walk_error(error):
        raise error
    for parent, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        parent = Path(parent)
        inside_skipped = any(p in SKIPPED_DIRS for p in parent.relative_to(root).parts)
        for name in sorted(dirs + names):
            item = parent / name
            rel = item.relative_to(root).as_posix()
            base = item.name.lower()
            mode = item.lstat().st_mode
            special = stat.S_ISLNK(mode) or not (stat.S_ISREG(mode) or stat.S_ISDIR(mode))
            forbidden = base in UNAPPROVED or base == '.env' or base.startswith('.env.')
            if name in dirs and (special or forbidden):
                dirs.remove(name)
            if forbidden or special:
                coverage['skipped'].append(rel)
                if candidate:
                    flags.append({'path': rel, 'rule': 'forbidden_entry' if forbidden else 'unread_file_type'})
                continue
            if inside_skipped or name in SKIPPED_DIRS:
                coverage['skipped'].append(rel)
                continue
            if stat.S_ISDIR(mode):
                continue
            if item.suffix in SOURCE_SUFFIXES and item.stat().st_size <= LIMIT:
                data = file_body(item, LIMIT)
                try:
                    decoded = data.decode('utf-8')
                except UnicodeDecodeError:
                    decoded = None
                if decoded is not None and '\0' not in decoded:
                    files[rel] = sha(data)
                    coverage['scanned'].append(rel)
                    if candidate:
                        for key in ('literal_credential', 'private_key_marker'):
                            if RULES[key].search(decoded):
                                flags.append({'path': rel, 'rule': key})
                    continue
            files[rel] = file_body(item)
            coverage['hash_only'].append(rel)
    return files, coverage, flags


def job(token):
    if not re.fullmatch(r'[0-9a-f]{16}', token):
        raise Refused('Use the local review ID.')
    path = ROOT / token
    if not path.is_dir() or path.is_symlink():
        raise Refused('Unknown local review ID.')
    return path


def begin(target, candidate):
    target, candidate = target.resolve(strict=True), candidate.resolve(strict=True)
    if (not target.is_dir() or not candidate.is_dir() or target == candidate or target in candidate.parents
            or candidate in target.parents or ROOT in target.parents or ROOT in candidate.parents):
        raise Refused('Use separate local target and candidate directories.')
    base, _, _ = inventory(target, candidate=False)
    files, coverage, flags = inventory(candidate, candidate=True)
    for rel, digest in files.items():
        path = Path(rel)
        if (STARTUP.intersection(path.parts) or path.name.lower() in CONFIG_NAMES) and base.get(rel) != digest:
            flags.append({'path': rel, 'rule': 'unreviewed_startup_configuration'})
    info = {'coverage': coverage, 'findings': flags}
    if flags:
        save(ROOT / 'last-refusal.json', info)
        raise Refused('Candidate blocked before agent use. See the private preflight receipt.')
    token = secrets.token_hex(8)
    place = ROOT / token
    place.mkdir(mode=0o700)
    save(place / 'preflight.json', info)
    save(place / 'baseline.json', {'target': str(target), 'candidate': str(candidate),
                                  'target_manifest': base, 'candidate_manifest': files})
    return token


def inspect(place):
    record = read(place / 'baseline.json')
    target, candidate = Path(record['target']), Path(record['candidate'])
    base, _, _ = inventory(target, candidate=False)
    if base != record['target_manifest']:
        raise Refused('The trusted source baseline changed.')
    old = record['candidate_manifest']
    files, coverage, flags = inventory(candidate, candidate=True)
    patch = []
    for rel in sorted(old.keys() | files.keys()):
        if old.get(rel) == files.get(rel):
            continue
        path = Path(rel)
        if (not rel.startswith('src/') or path.suffix not in SOURCE_SUFFIXES or
                path.name.lower() in PROTECTED or re.search(r'(?:^|/)(?:tests?|specs?)/|(?:tests?|spec)\.', rel, re.I)):
            flags.append({'path': rel, 'rule': 'protected_or_outside_source_scope'})
            continue
        if not re.fullmatch(r'[A-Za-z0-9_./-]+', rel) or old.get(rel) != base.get(rel):
            flags.append({'path': rel, 'rule': 'unmatched_source_baseline'})
            continue
        left = file_body(target / rel, LIMIT) if rel in old else b''
        right = file_body(candidate / rel, LIMIT) if rel in files else b''
        if ((rel in old and sha(left) != old[rel]) or (rel in files and sha(right) != files[rel])
                or any(data and (b'\0' in data or b'\r' in data or not data.endswith(b'\n')) for data in (left, right))):
            raise Refused('Source changed during review or needs LF-terminated UTF-8.')
        lines = list(difflib.unified_diff(left.decode().splitlines(keepends=True), right.decode().splitlines(keepends=True),
                                          'a/'+rel if rel in old else '/dev/null', 'b/'+rel if rel in files else '/dev/null'))
        added = ''.join(x[1:] for x in lines[3:] if x.startswith('+'))
        for key, rule in RULES.items():
            if rule.search(added):
                flags.append({'path': rel, 'rule': key})
        patch.extend(lines)
    if not patch and not flags:
        flags.append({'rule': 'no_reviewable_patch'})
    data = ''.join(patch).encode()
    status = {'review_digest': seal({'patch': sha(data), 'target': base, 'candidate': files}),
              'coverage': coverage, 'findings': flags}
    save(place / 'review.json', status)
    if flags:
        raise Refused('Candidate blocked. Inspect the private review receipt.')
    return status, data, candidate, files


def require_approval(place, status):
    path = place / 'approval.json'
    if not path.is_file() or read(path)['review_digest'] != status['review_digest']:
        raise Refused('The independent reviewer has not approved this exact version.')


def offline(*args):
    if sys.platform != 'darwin':
        raise Refused('The native build and signing demo needs macOS.')
    subprocess.run(['/usr/bin/sandbox-exec', '-p', '(version 1) (allow default) (deny network*)',
                    *map(str, args)], check=True, timeout=90)


def product_manifest(root):
    result = {}
    for name in MACH_NAMES:
        p = root / name
        if p.is_symlink() or not p.exists():
            raise Refused('Missing or linked build product.')
        if p.is_dir():
            for leaf in sorted(p.rglob('*')):
                if leaf.is_symlink():
                    raise Refused('The sample only packages regular bundle contents.')
                if leaf.is_file():
                    result[str(leaf.relative_to(root))] = [file_body(leaf), stat.S_IMODE(leaf.stat().st_mode)]
                elif leaf.is_dir():
                    result[str(leaf.relative_to(root)) + '/'] = 'directory'
                else:
                    raise Refused('Special file in the bundle.')
        else:
            result[name] = [file_body(p), stat.S_IMODE(p.stat().st_mode)]
    return result


def execute(args):
    if args.action == 'begin':
        print(begin(Path(args.token), Path(args.candidate)))
        return
    place = job(args.token)
    status, patch, candidate, manifest = inspect(place)
    if args.action == 'check':
        print(status['review_digest'])
    elif args.action == 'diff':
        sys.stdout.buffer.write(patch)
    elif args.action == 'approve':
        if args.digest != status['review_digest']:
            raise Refused('Approval must identify the exact reviewed digest.')
        save(place / 'approval.json', {'review_digest': args.digest})
    else:
        require_approval(place, status)
        if args.action == 'export':
            with Path(args.output).open('xb') as f:
                f.write(patch)
        elif args.action == 'build-demo':
            build_id = secrets.token_hex(8)
            output = place / build_id
            bin_dir = output / 'ReviewDemo.app/Contents/MacOS'
            bin_dir.mkdir(parents=True)
            inputs = output / 'input'
            inputs.mkdir()
            for name in ('App.swift', 'Helper.swift'):
                rel = 'src/' + name
                body = file_body(candidate / rel, LIMIT)
                if manifest.get(rel) != sha(body):
                    raise Refused('Synthetic input changed after approval.')
                (inputs / name).write_bytes(body)
            contents = bin_dir.parent
            import plistlib
            (contents / 'Info.plist').write_bytes(plistlib.dumps({
                'CFBundleIdentifier': 'org.example.review-demo', 'CFBundleExecutable': 'ReviewDemo',
                'CFBundlePackageType': 'APPL', 'CFBundleShortVersionString': '1.0', 'CFBundleVersion': '1'}))
            for name, product in [('App.swift', bin_dir / 'ReviewDemo'), ('Helper.swift', output / 'reviewed-helper')]:
                offline('/usr/bin/swiftc', '-module-cache-path', output / 'cache', inputs / name, '-o', product)
            save(output / 'build.json', {'review_digest': status['review_digest'], 'products': product_manifest(output)})
            print(build_id)
        elif args.action == 'package-demo':
            if not re.fullmatch(r'[0-9a-f]{16}', args.build):
                raise Refused('Supply a valid demo build ID.')
            built = place / args.build
            receipt = read(built / 'build.json')
            if receipt['review_digest'] != status['review_digest'] or product_manifest(built) != receipt['products']:
                raise Refused('The demo products do not match the reviewed build.')
            dest = Path(args.output).resolve()
            dest.mkdir()
            try:
                shutil.copytree(built / MACH_NAMES[0], dest / MACH_NAMES[0], symlinks=True, copy_function=shutil.copy)
                shutil.copy(built / MACH_NAMES[1], dest / MACH_NAMES[1], follow_symlinks=False)
                if product_manifest(dest) != receipt['products']:
                    raise Refused('Product bytes changed while copying.')
                for name in MACH_NAMES:
                    offline('/usr/bin/codesign', '--force', '--sign', '-', dest / name)
                    offline('/usr/bin/codesign', '--verify', '--strict', dest / name)
                save(built / 'package.json', {'review_digest': status['review_digest'], 'signed': product_manifest(dest)})
            except BaseException:
                shutil.rmtree(dest)
                raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('begin', 'check', 'diff', 'approve', 'export', 'build-demo', 'package-demo'))
    p.add_argument('token', help='target directory for begin, local review ID otherwise')
    p.add_argument('--candidate')
    p.add_argument('--digest')
    p.add_argument('--output')
    p.add_argument('--build')
    args = p.parse_args()
    for action, arg in {'begin':'candidate','approve':'digest','export':'output','package-demo':'output'}.items():
        if args.action == action and not getattr(args, arg):
            p.error(f'{action} requires --{arg}')
    if args.action == 'package-demo' and not args.build:
        p.error('package-demo requires --build')
    os.umask(0o077)
    try:
        reject_claude()
        with operator_lock():
            execute(args)
    except (Refused, ClientRefused) as e:
        print(f'Blocked: {e}', file=sys.stderr)
        return 2
    except (OSError, ValueError, subprocess.SubprocessError):
        print('Blocked: local review or build evidence could not be verified.', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
