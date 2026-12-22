# Patch Handoff

## Start here

- Read [the project quick start](README.md) and [the install guide](docs/AGENT-INSTALL.md). This repository is a public reference implementation with synthetic examples.
- Use [security-and-hardening](skills/security-and-hardening/SKILL.md) when assessing implementation risk. Use [code-review-and-quality](skills/code-review-and-quality/SKILL.md) when reviewing an actual diff.
- Verify a fresh checkout with `python3 -B examples/acceptance.py`. The optional `--mac` test runs a synthetic Swift build and ad-hoc signing on a Mac with Apple tools already installed.

## Install only when requested

1. Confirm the local target project and the selected agent. Preview with `python3 -B tools/install.py --target "/path/to/project" --agent both --dry-run`.
2. If the operator requested installation and the preview has no conflicts, run the same command without `--dry-run`. For one client, use `--agent codex` or `--agent claude-code`.
3. In the destination project, run `python3 -B tools/patch-handoff/examples/acceptance.py`. Inspect any conflicting installed Skill rather than replacing it. Use the destination's existing project instructions and release process.

## For a handoff

- Keep the author in a minimal local candidate. Preflight before the author opens it. Private inputs, credentials and audit evidence belong in the approved local workspace.
- Use an independent reviewer for the diff and tests. Approval belongs to an exact review digest. Any change after approval requires review again.
- The demo exports an approved patch. Use an authorized project merge and build gate for production. Keep actual package publication and account changes under the operator's control.
- The installer copies only the two pinned Skills plus the local reference tools and guides. Configure runtime hooks separately after project approval. [MITNC guide](docs/MITNC.md) is a separate licensing decision.
