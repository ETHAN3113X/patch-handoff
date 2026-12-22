# Codex installation and automation · 终端安装与自动化

[Home](../README.md) · [Skills](SKILLS.md) · [Workflow](WORKFLOW.md)

| Stage | Operator action |
| --- | --- |
| Pull | Clone into a trusted workspace. Running the local synthetic demo is separate from installation. |
| Install | Start Codex and ask its tool session to run the installer for one approved project. |
| Activate | Review and trust the project's hooks in Codex, then open a new session. |
| Review | Trusted hooks collect local evidence. An independent reviewer signs off on the exact diff. |

## 1. Run the local example / 先跑本机示例

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B examples/acceptance.py
```

This synthetic demo needs Python 3.10+ on macOS or Linux. Add `--mac` on a Mac with Apple tools for the build and signing demo.

## 2. Install into a specific project / 只用 Codex 安装

Start `codex` from the cloned toolkit, then ask it to run the following commands through its tool session for one approved target. A plain terminal or a recognized Claude session cannot install. The runtime check recognizes Codex shell markers and does not authenticate an identity.

```sh
python3 -B tools/install.py --target "/path/to/project" --dry-run
python3 -B tools/install.py --target "/path/to/project"
```

Installation creates project-local Codex Skills, review instructions, lifecycle hooks and a Claude Code policy that denies tools and submitted prompts. It stops on conflicting existing files and leaves the target project's root license and both clients' global settings untouched.

## 3. Run in the destination / 在目标项目验收

Open the destination in Codex. In `/hooks` or **Review hooks**, inspect and trust the installed project hooks, then open a new session. Trusted hooks start the local baseline, add review instructions, reject covered tool attempts, and write a local stop receipt. The two project-local Skills are available to Codex. Explicit invocation with `$security-and-hardening` and `$code-review-and-quality` is also supported. [Codex hook trust](https://learn.chatgpt.com/docs/hooks#review-and-trust-hooks)

```sh
python3 -B tools/patch-handoff/examples/acceptance.py
```

## 4. Terminal automation / 终端自动化

| Command | Who runs it |
| --- | --- |
| `check` | Local automation or reviewer. A nonzero status stops the pipeline. |
| `diff` and `approve` | An independent reviewer who read the exact patch and verified its behavior. |
| `export` | Local automation, after approval of the same review digest. |

```sh
python3 -B tools/patch-handoff/tools/guard.py check "$REVIEW_ID"
python3 -B tools/patch-handoff/tools/guard.py approve "$REVIEW_ID" --digest "$REVIEWED_DIGEST"
python3 -B tools/patch-handoff/tools/guard.py export "$REVIEW_ID" --output reviewed.patch
```

Run approval as a separate reviewer action. The [GitHub Actions job](../.github/workflows/acceptance.yml) exercises synthetic inputs and does not upload local receipts or replace your production merge gate.

## 5. Client and license boundary / 客户端与许可边界

Claude Code project settings deny tools and disable local auto memory when the client honors the included policy. The synchronous `UserPromptSubmit` hook blocks a submitted prompt before a model request. A native CLI test used a synthetic project and a loopback-only mock, which received zero model requests. Claude Code can still load local project instructions before a prompt is submitted. Use an access-controlled workspace to restrict file access, and keep project settings and hooks enabled to enforce the local prompt block. [Claude Code permissions](https://code.claude.com/docs/en/permissions) · [Claude Code hooks](https://code.claude.com/docs/en/hooks#userpromptsubmit) · [MITNC scope](MITNC.md)
