"""Supported-client check for cooperative local agent environments."""

import os


class ClientRefused(ValueError):
    pass


def reject_claude(env=None):
    if env is None:
        env = os.environ
    if any(env.get(name) for name in ('CLAUDECODE', 'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_PROJECT_DIR')):
        raise ClientRefused('Claude Code is disabled for Patch Handoff.')


def require_codex(env=None):
    if env is None:
        env = os.environ
    reject_claude(env)
    # This recognizes a normal Codex tool shell. It is not cryptographic identity.
    if not env.get('CODEX_THREAD_ID') or not env.get('CODEX_SHELL'):
        raise ClientRefused('Install Patch Handoff from a Codex tool session.')
