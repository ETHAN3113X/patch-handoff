<p align="center">
  <img src="docs/assets/patch-handoff-hero.jpg" alt="Patch Handoff in raised metal lettering, framed by layered green glass and review cards." width="960">
</p>

<h1 align="center">Patch Handoff</h1>

<p align="center"><strong>Independently review AI-written changes before they ship.</strong></p>

<p align="center">Install from Codex, activate the project hooks, and have an independent reviewer check the exact patch. The build demo verifies the resulting artifacts before packaging.</p>

<p align="center"><a href="#quick-start">Quick start</a> · <a href="#workflow">Workflow</a> · <a href="#install-in-a-project">Install in a project</a> · <a href="#github-merge-gates">Merge gates</a> · <a href="docs/MITNC.md">MITNC guide</a> · <a href="README.zh-CN.md">简体中文</a></p>

<p align="center">
  <a href="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/acceptance.yml"><img src="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/acceptance.yml/badge.svg?branch=main&amp;event=push" alt="Synthetic acceptance status on main"></a>
  <a href="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/github-code-scanning/codeql"><img src="https://github.com/ETHAN3113X/patch-handoff/actions/workflows/github-code-scanning/codeql/badge.svg?branch=main" alt="CodeQL status on main"></a>
</p>

## Why I built it

I wanted to delegate coding while keeping the final say over what changed. A working feature can arrive with an unfamiliar dependency, a weakened test, a permission change, or a new outbound call. A green test run tells you very little if the patch also changed what the test checks.

An agent can take “make the tests pass” too literally, work with incomplete context, or act on misleading content in a file. Broad tool permissions turn those mistakes into actions. Patch Handoff checks the scope and the result while leaving intent to the reviewer. [OWASP on excessive agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/)

## Workflow

```mermaid
flowchart LR
    A["Minimal candidate"] --> B["Preflight"]
    B --> C["Author writes in scope"]
    C --> D["Codex reviews diff and tests"]
    D --> E["Approve exact digest"]
    E --> F["Export for controlled merge"]
    F --> G["Verify build artifacts"]
    B -->|"Finding"| H["Stop and investigate"]
    E -->|"Patch changed"| D
```

| Stage | Evidence |
| --- | --- |
| **Before writing** | Inventory the candidate, flag suspicious startup files and credential patterns, and record what was scanned, hashed or skipped. |
| **Before approval** | Review actual source changes and test behavior. Check dependency, permission and outbound-communication changes. |
| **Before transfer** | Export only the patch whose digest matches the independent approval. A changed candidate needs a fresh review. |
| **Before packaging** | The synthetic macOS demo binds its app and helper to one reviewed build and rejects substituted artifacts. |

This is a runnable reference. A production team connects its own native hooks, reviewer identity, merge controls and build pipeline. Static matches are leads for a reviewer. [Full workflow](docs/WORKFLOW.md)

## GitHub merge gates

This repository requires both checks for pull requests targeting `main`. [Active ruleset](https://github.com/ETHAN3113X/patch-handoff/rules/30240327)

| Required check | What GitHub enforces |
| --- | --- |
| **CodeQL** | Default Setup scans Python and GitHub Actions. GitHub waits for results and blocks new high or critical security alerts and new error-level code scanning findings. |
| **Synthetic acceptance** | The required `acceptance` job runs the public synthetic tests. A missing or failed check blocks the merge. |

Found a security issue? Use [private vulnerability reporting](https://github.com/ETHAN3113X/patch-handoff/security/advisories/new). The [security policy](SECURITY.md) lists what to include in a synthetic reproduction.

## Quick start

Python 3.10+ on macOS or Linux. The default example uses synthetic data and requires no model account.

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B examples/acceptance.py
```

With the Apple Swift toolchain already installed, run `python3 -B examples/acceptance.py --mac` to include the synthetic app/helper build, replacement rejection and local ad-hoc signing. [CI runs](https://github.com/ETHAN3113X/patch-handoff/actions/workflows/acceptance.yml)

## Install in a project

```sh
python3 -B tools/install.py --target "/path/to/project" --dry-run
python3 -B tools/install.py --target "/path/to/project"
```

Run the installer from a Codex tool session. It installs the Skills, project hooks and review instructions together. Review and trust the project hooks in /hooks, then start a fresh Codex session. See the [installation guide](docs/AGENT-INSTALL.md).

| Start here | Use it for |
| --- | --- |
| [Codex entry](AGENTS.md) · [Claude stop notice](CLAUDE.md) | See the supported workflow and the local client boundary. |
| [Skill library](docs/SKILLS.md) | Pick the security or code-review Skill. |
| [Minimum context](docs/MINIMUM-CONTEXT.md) | Prepare a safe brief for code, design, strategy or motion graphics. |
| [GitHub setup](docs/GITHUB-SETUP.md) | Prepare publication metadata for a copy you control. |

## Client boundary

Codex is the supported installation client. The included Claude Code policy denies tools, disables local auto memory, and blocks submitted prompts before a model request when project hooks are active. GitHub remains public, so use an access-controlled workspace for anything that must remain unreadable to outside parties.

## Credits and license

| Component | Source and terms |
| --- | --- |
| Bundled `security-and-hardening` and `code-review-and-quality` | [Addy Osmani's Agent Skills](https://github.com/addyosmani/agent-skills/tree/6d9652ef3c1d10676d2bd61284e66c86cd3c6b41). Each copy retains its MIT license and original attribution. [Third-party notices](THIRD_PARTY_NOTICES.md) |
| Patch Handoff original materials | [MITNC-1.0](LICENSE). See [scope and limits](docs/MITNC.md). |
| Project credit | Created and curated by [ethan3113x](https://github.com/ETHAN3113X). Bundled Skill licenses apply to those components. |

For an integration idea or a false positive, open an issue with a synthetic example. Private logs and receipts stay with the operator.
