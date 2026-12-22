# Patch Handoff

[简体中文](README.zh-CN.md)

Local anti-tampering checks for Claude Code changes, independent Codex review, and an MITNC release guide.

Patch Handoff turns an AI-authored patch into a handoff a second reviewer can inspect. The preflight checks a minimal candidate workspace. An independent reviewer audits the diff and approves one exact revision. The demo exports only that approved patch and illustrates how to bind a package to reviewed build artifacts.

## Quick start

Run these commands from the repository root with Python 3.10+ on macOS or Linux.

```sh
python3 -B examples/acceptance.py
```

The synthetic exercise tests preflight rejection, protected tests and lockfiles, credential redaction, missing and stale approvals, and approved patch export. On macOS with the Apple Swift toolchain already installed, add `--mac` for a local synthetic app/helper build, artifact substitution rejection and ad-hoc signing.

## Project-only installation

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B tools/install.py --target "/path/to/project" --agent both --dry-run
python3 -B tools/install.py --target "/path/to/project" --agent both
```

Select `codex` or `claude-code` for one client. Installation preserves modified existing copies and only writes to the target project. It copies the two pinned Skills to the clients' discovery paths and places the reference tools and documentation under `tools/patch-handoff/`.

To activate the author/reviewer guidance in a new project, add `--activate` to the preview and install commands. The installer creates missing project instruction files and refuses conflicting ones. Start a new agent session from the target root. Use `$security-and-hardening` and `$code-review-and-quality` in Codex, or `/security-and-hardening` and `/code-review-and-quality` in Claude Code when you want an explicit invocation.

From the target project root, verify the installed copy.

```sh
python3 -B tools/patch-handoff/examples/acceptance.py
```

Agents opening this repository start with [AGENTS.md](AGENTS.md) or [CLAUDE.md](CLAUDE.md). Follow the [install and handoff guide](docs/AGENT-INSTALL.md) to onboard a team.

## Automate acceptance and handoffs

This repository's [GitHub Actions workflow](.github/workflows/acceptance.yml) runs the synthetic suite on main pushes and pull requests. In a target project, run the installed acceptance command in an approved local runner. Keep the review and receipt commands on the same authorized machine. `guard.py check` scans a candidate and `guard.py export` refuses a missing or stale independent approval. Keep the approval step separate from automation. See [terminal automation](docs/AGENT-INSTALL.md#4-terminal-automation--终端自动化).

## Controls and references

| Control | Where to look |
| --- | --- |
| Preflight and local static signals for credentials, startup config, test or dependency changes and unexpected network/capture code | [Workflow](docs/WORKFLOW.md) · [Reference gate](tools/guard.py) |
| Independent review of the exact patch and a separate local build/package demo | [Synthetic acceptance](examples/acceptance.py) |
| Two pinned upstream review Skills | [Security and hardening](skills/security-and-hardening/SKILL.md) · [Code review and quality](skills/code-review-and-quality/SKILL.md) |
| Minimal context for code, design, strategy and motion graphics | [Context templates](docs/MINIMUM-CONTEXT.md) |
| MITNC selection and release considerations | [MITNC guide](docs/MITNC.md) |

This repository contains a synthetic reference gate. It exports an approved patch for your existing merge process. Production hooks, reviewer identity, branch protection and packaging controls need separate acceptance on the target project. Static signals need an independent reviewer to assess intent and behavior.

The two upstream Skills retain their original MIT notices. See [third-party notices](THIRD_PARTY_NOTICES.md).
