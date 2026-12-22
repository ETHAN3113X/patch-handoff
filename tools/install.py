#!/usr/bin/env python3
"""Install the pinned Skills and local examples into an explicit project."""

import argparse
import hashlib
import json
from pathlib import Path
import shlex
import shutil
import sys
import tempfile

from client_policy import require_codex

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ('security-and-hardening', 'code-review-and-quality')
KIT_FILES = ('tools/guard.py', 'examples/acceptance.py', 'docs/WORKFLOW.md',
             'docs/MINIMUM-CONTEXT.md', 'docs/MITNC.md', 'THIRD_PARTY_NOTICES.md',
             'skills/UPSTREAM.json', 'tools/client_policy.py', 'tools/project_hook.py', 'LICENSE')


def verify_skills():
    manifest = json.loads((ROOT / 'skills/UPSTREAM.json').read_bytes())['file_sha256']
    for name in SKILLS:
        source = ROOT / 'skills' / name
        paths = list(source.rglob('*'))
        if source.is_symlink() or any(p.is_symlink() or not (p.is_file() or p.is_dir()) for p in paths):
            raise ValueError(f'Invalid path in the bundled Skill {name}.')
        actual = {p.relative_to(source).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in paths if p.is_file()}
        if actual != manifest.get(name):
            raise ValueError(f'The bundled Skill {name} differs from its pinned file manifest.')


def check_destination(target, destination):
    for parent in (*destination.parents, destination):
        if parent == target or target in parent.parents:
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f'Non-directory or link in installation path: {parent.relative_to(target)}')


def same_tree(before, after):
    def file_map(root):
        entries = list(root.rglob('*'))
        if any(p.is_symlink() or not (p.is_file() or p.is_dir()) for p in entries):
            raise ValueError('An existing installation contains an unsupported file type.')
        return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).digest()
                for p in entries if p.is_file()}
    return file_map(before) == file_map(after)


def setup_instructions(target):
    hook = target / 'tools/patch-handoff/tools/project_hook.py'
    argv = [sys.executable, '-B', str(hook), '--project', str(target)]
    hooks = {}
    for event in ('SessionStart', 'PreToolUse', 'Stop'):
        command = shlex.join([*argv, event])
        hooks[event] = [{'hooks': [{'type': 'command', 'command': command, 'timeout': 20}]}]
    items = {
        'AGENTS.md': (ROOT / 'templates/PROJECT-INSTRUCTIONS.md').read_bytes(),
        'CLAUDE.md': (ROOT / 'CLAUDE.md').read_bytes(),
        '.claude/settings.json': (ROOT / '.claude/settings.json').read_bytes(),
        '.codex/hooks.json': (json.dumps({'hooks': hooks}, indent=2) + '\n').encode(),
    }
    pending = []
    for name, body in items.items():
        path = target / name
        check_destination(target, path.parent)
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.read_bytes() != body)):
            raise ValueError(f'Activation conflicts with {name}. Use a clean project or reconcile the settings by review.')
        if not path.exists():
            pending.append((path, body))
    return pending


def install(target, dry_run):
    require_codex()
    verify_skills()
    instructions = setup_instructions(target)
    with tempfile.TemporaryDirectory(prefix='patch-handoff-install-') as folder:
        bundled = Path(folder) / 'kit'
        for rel in KIT_FILES:
            dst = bundled / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, dst)
        plans = [(ROOT / 'skills' / name, target / '.agents/skills' / name) for name in SKILLS]
        plans.append((bundled, target / 'tools' / 'patch-handoff'))
        changes = []
        for source, destination in plans:
            check_destination(target, destination)
            label = destination.relative_to(target)
            if destination.exists():
                if not same_tree(source, destination):
                    raise ValueError(f'Install conflict at {label}. Existing files were preserved.')
                print(f'Already present: {label}')
            else:
                changes.append((source, destination))
        if dry_run:
            for _, destination in changes:
                print(f'Would install: {destination.relative_to(target)}')
            for path, _ in instructions:
                print(f'Would activate: {path.relative_to(target)}')
            return
        created = []
        created_instructions = []
        parent_dirs = []

        def make_parents(destination):
            for parent in reversed(destination.parents):
                if target in parent.parents and not parent.exists():
                    parent.mkdir()
                    parent_dirs.append(parent)

        try:
            for source, destination in changes:
                check_destination(target, destination)
                make_parents(destination)
                # Reserve only an absent directory, then copy the verified local payload.
                destination.mkdir()
                created.append(destination)
                shutil.copytree(source, destination, dirs_exist_ok=True)
                print(f'Installed: {destination.relative_to(target)}')
            for path, body in instructions:
                check_destination(target, path.parent)
                make_parents(path)
                with path.open('xb') as file:
                    created_instructions.append(path)
                    file.write(body)
                print(f'Installed project policy: {path.relative_to(target)}')
        except OSError:
            for path in reversed(created_instructions):
                path.unlink()
            for directory in reversed(created):
                shutil.rmtree(directory)
            for parent in reversed(parent_dirs):
                try:
                    parent.rmdir()
                except OSError:
                    pass
            raise
        print('Open the target in a new Codex session and review its hooks in /hooks. Trusted hooks run automatically.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', type=Path, required=True, help='existing local project directory')
    parser.add_argument('--agent', choices=('codex',), default='codex')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--activate', action='store_true', help='compatibility flag; project activation is now part of installation')
    args = parser.parse_args()
    try:
        target = args.target.expanduser().resolve(strict=True)
        if not target.is_dir() or target in (Path(target.anchor), Path.home().resolve()):
            raise ValueError('Choose an existing project directory.')
        install(target, args.dry_run)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'Installation stopped: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
