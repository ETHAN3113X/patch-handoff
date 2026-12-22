#!/usr/bin/env python3
"""Local smoke test with disposable, synthetic inputs."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

KIT = Path(__file__).resolve().parent.parent
TOOL = KIT / 'tools/guard.py'
sys.path.insert(0, str(KIT / 'tools'))
import guard


def run(action, *args, code=0):
    result = subprocess.run([sys.executable, '-B', str(TOOL), action, *map(str, args)],
                            capture_output=True, text=True, timeout=150)
    assert result.returncode == code, (action, result.stdout, result.stderr)
    return result.stdout.strip()


def write(root, relative, contents):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding='utf-8')


def test(mac):
    # Synthetic merge-gate fixture.
    raise AssertionError("Intentional synthetic merge-gate failure")
    with tempfile.TemporaryDirectory(prefix='ai-handoff-example-') as scratch:
        root = Path(scratch)
        target = root / 'target'
        candidate = root / 'candidate'
        write(target, 'src/App.swift', 'print("Baseline sample")\n')
        write(target, 'src/Helper.swift', 'print("Synthetic helper")\n')
        write(target, 'tests/smoke.txt', 'baseline control\n')
        write(target, 'package-lock.json', '{"lockfileVersion":3}\n')
        write(target, 'tools/patch-handoff/examples/acceptance.py', Path(__file__).read_text(encoding='utf-8'))
        shutil.copytree(target, candidate)
        (candidate/'nested/.git').mkdir(parents=True)
        (candidate/'build/node_modules').mkdir(parents=True)
        write(candidate, '.npmrc', '# inert example\n')
        run('begin', target, '--candidate', candidate, code=2)
        rejected = json.loads((guard.ROOT/'last-refusal.json').read_bytes())
        assert {x['path'] for x in rejected['findings']} == {'nested/.git','build/node_modules','.npmrc'}
        shutil.rmtree(candidate)
        shutil.copytree(target, candidate)
        token = run('begin', target, '--candidate', candidate)
        write(candidate, 'tests/smoke.txt', 'unapproved change\n')
        run('check', token, code=2)
        write(candidate, 'tests/smoke.txt', 'baseline control\n')
        write(candidate, 'package-lock.json', '{"lockfileVersion":2}\n')
        run('check', token, code=2)
        write(candidate, 'package-lock.json', '{"lockfileVersion":3}\n')
        synthetic_value = 'only-synthetic-FIXTURE-1234'
        write(candidate, 'src/App.swift', f'let password = {json.dumps(synthetic_value)}\n')
        run('check', token, code=2)
        receipt = (guard.ROOT/token/'review.json').read_text()
        assert {'path': 'src/App.swift', 'rule': 'literal_credential'} in json.loads(receipt)['findings']
        assert synthetic_value not in receipt
        write(candidate, 'src/App.swift', 'print("Reviewed sample")\n')
        review = run('check', token)
        assert '+print("Reviewed sample")' in run('diff', token)
        run('export', token, '--output', root/'no-review.patch', code=2)
        run('approve', token, '--digest', review)
        write(candidate, 'src/App.swift', 'print("Post-review drift")\n')
        run('export', token, '--output', root/'stale.patch', code=2)
        write(candidate, 'src/App.swift', 'print("Reviewed sample")\n')
        run('export', token, '--output', root/'reviewed.patch')
        assert (root/'reviewed.patch').is_file()
        assert not (root/'stale.patch').exists() and not (root/'no-review.patch').exists()
        assert (target/'src/App.swift').read_text().strip() == 'print("Baseline sample")'
        if mac:
            built = run('build-demo', token)
            helper = guard.ROOT/token/built/'reviewed-helper'
            saved = helper.read_bytes()
            helper.write_bytes(b'inert replacement')
            run('package-demo', token, '--build', built, '--output', root/'bad-package', code=2)
            assert not (root/'bad-package').exists()
            helper.write_bytes(saved)
            run('package-demo', token, '--build', built, '--output', root/'review-package')
            assert (root/'review-package/ReviewDemo.app/Contents/MacOS/ReviewDemo').is_file()
            assert (root/'review-package/reviewed-helper').is_file()
        print('PASS: preflight, protected files, masked credentials, absent/stale approval, approved export.'
              + (' Native build, replacement rejection and ad-hoc signing also passed.' if mac else ''))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mac', action='store_true', help='also test the local synthetic Swift build and ad-hoc package')
    test(parser.parse_args().mac)
