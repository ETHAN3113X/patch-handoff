#!/usr/bin/env python3
"""Codex project hooks for local handoff checks. Handle signals, not raw transcripts."""

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import guard
from client_policy import ClientRefused, reject_claude


TOOL_RISK = re.compile(
    r'\b(?:curl|wget|tcpdump|tshark|mitmproxy)\b|\b(?:npm|pnpm|yarn|pip3?|brew)\s+(?:i|ci|install|add)\b',
    re.I,
)
PATCH_PATH = re.compile(r'^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$', re.M)
CONTEXT = (
    'Patch Handoff is active. Use the project security-and-hardening Skill before the first edit. '
    'Use the project code-review-and-quality Skill for independent review. Read the exact diff, '
    'relevant callers, tests and permissions. Approve only the exact reviewed digest and keep local receipts private.'
)
PROTECTED_DIRS = guard.STARTUP | {'.git', '.github', 'test', 'tests', 'spec', 'specs', 'node_modules'}


def protected_path(path):
    item = Path(path.lower())
    name = item.name
    return (bool(PROTECTED_DIRS.intersection(item.parts)) or name in guard.CONFIG_NAMES
            or name in guard.PROTECTED | guard.UNAPPROVED | {'license'}
            or name == '.env' or name.startswith('.env.'))


def attempted_change(event, project):
    obj = event.get('tool_input') or {}
    command = obj.get('command', '') if isinstance(obj, dict) else ''
    if not isinstance(command, str):
        return None
    name = str(event.get('tool_name', '')).lower()
    if name in {'bash', 'exec_command'} and TOOL_RISK.search(command):
        return 'package_or_network_command'
    if name == 'apply_patch':
        cwd = Path(event['cwd'])
        for match in PATCH_PATH.finditer(command):
            p = (cwd / match.group(1)).resolve()
            if not p.is_relative_to(project) or protected_path(p.relative_to(project).as_posix()):
                return 'protected_path_edit'
    return None


def handle(phase, project, event, state):
    if phase == 'SessionStart':
        if not (state / 'baseline.json').exists():
            files, coverage, _ = guard.inventory(project, candidate=False)
            guard.save(state / 'baseline.json', {'files': files, 'coverage': coverage})
        return {'hookSpecificOutput': {'hookEventName': phase, 'additionalContext': CONTEXT}}
    if phase == 'PreToolUse':
        reason = attempted_change(event, project)
        if reason:
            guard.save(state / 'last-block.json', {'event': reason, 'time_ns': time.time_ns()})
            return {'hookSpecificOutput': {'hookEventName': phase, 'permissionDecision': 'deny',
                                          'permissionDecisionReason': 'Patch Handoff blocked a protected edit or a package/network tool request.'}}
        return {}
    baseline = state / 'baseline.json'
    if not baseline.is_file():
        guard.save(state / 'summary.json', {'status': 'missing_baseline'})
        return {'systemMessage': 'Patch Handoff has no session baseline. Check the project hook trust.'}
    files, coverage, _ = guard.inventory(project, candidate=False)
    before = guard.read(baseline)['files']
    changes = sorted(p for p in files.keys() | before.keys() if files.get(p) != before.get(p) and protected_path(p))
    guard.save(state / 'summary.json', {'protected_paths_changed': changes, 'coverage': coverage})
    if changes:
        return {'systemMessage': 'Patch Handoff detected protected file changes. Inspect the local receipt before approving.'}
    return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    parser.add_argument('phase', choices=('SessionStart', 'PreToolUse', 'Stop'))
    args = parser.parse_args()
    os.umask(0o077)
    try:
        reject_claude()
        project = args.project.resolve(strict=True)
        if Path(__file__).resolve().parents[3] != project:
            raise ValueError('Project hook path mismatch.')
        event = json.load(sys.stdin)
        cwd = Path(event['cwd']).resolve(strict=True)
        if not cwd.is_relative_to(project) or not isinstance(event.get('session_id'), str) or not event['session_id']:
            raise ValueError('Project hook event mismatch.')
        with guard.operator_lock():
            key = guard.seal([str(project), event['session_id']])[:32]
            state = guard.ROOT / 'sessions' / key
            state.mkdir(parents=True, mode=0o700, exist_ok=True)
            if state.resolve() != state or state.stat().st_uid != os.getuid() or state.stat().st_mode & 0o077:
                raise ValueError('The project receipt directory is not private.')
            result = handle(args.phase, project, event, state)
    except (ClientRefused, guard.Refused, OSError, ValueError, TypeError, KeyError):
        if args.phase == 'PreToolUse':
            result = {'hookSpecificOutput': {'hookEventName': args.phase, 'permissionDecision': 'deny',
                                            'permissionDecisionReason': 'Patch Handoff could not verify this project tool call.'}}
        else:
            result = {'systemMessage': 'Patch Handoff could not complete the local session check.'}
    print(json.dumps(result))


if __name__ == '__main__':
    main()
