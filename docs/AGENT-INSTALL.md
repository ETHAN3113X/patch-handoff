# Terminal install and automation · 终端安装与自动化

[Home](../README.md) · [Skills](SKILLS.md) · [Workflow](WORKFLOW.md)

| 你要做什么 | 从哪里开始 |
| --- | --- |
| 看它能挡住哪些交付 | [本机合成示例](#1-run-the-local-example--先跑本机示例) |
| 让 Codex 或 Claude Code 读到 Skill | [项目级安装](#2-install-into-a-specific-project--安装到指定项目) |
| 用命令行串接交付检查 | [终端自动化](#4-terminal-automation--终端自动化) |

## 1. Run the local example / 先跑本机示例

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B examples/acceptance.py
```

The default run needs Python 3.10+ on macOS or Linux and uses synthetic files. Add `--mac` on a Mac with the Apple Swift toolchain for the build and signing demo. Use `git pull --ff-only` to refresh an existing clean checkout. Installed Skills are reviewed separately when they differ.

## 2. Install into a specific project / 安装到指定项目

```sh
python3 -B tools/install.py --target "/path/to/project" --agent both --dry-run
python3 -B tools/install.py --target "/path/to/project" --agent both
```

| Install choice | Result |
| --- | --- |
| `--agent codex` | Copies the two pinned Skills into the target project's `.agents/skills/`. |
| `--agent claude-code` | Copies them into the target project's `.claude/skills/`. |
| `--agent both` | Installs both project-local paths and the tools in `tools/patch-handoff/`. |
| `--activate` | Creates missing project instructions. If instructions differ, review the [template](../templates/PROJECT-INSTRUCTIONS.md) and merge deliberately. |

> [!IMPORTANT]
> Use an approved target path. The installer preserves existing project instructions in its default mode and stops on install conflicts. Global settings, hooks and licenses stay outside installation scope.

[Codex Skill discovery](https://learn.chatgpt.com/docs/agent-configuration/skills) · [Claude Code Skill discovery](https://code.claude.com/docs/en/skills)

## 3. Run in the destination / 在目标项目验收

```sh
python3 -B tools/patch-handoff/examples/acceptance.py
```

Start a new session from the target project. For explicit activation, use `$security-and-hardening` or `$code-review-and-quality` in Codex and `/security-and-hardening` or `/code-review-and-quality` in Claude Code. The repo supplies a [Codex entry](../AGENTS.md) and a [Claude Code import](../CLAUDE.md). [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Claude Code project memory](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools)

## 4. Terminal automation / 终端自动化

| Command | Who runs it |
| --- | --- |
| `check` | Local automation or the reviewer. Stop if the status is nonzero. |
| `diff` and `approve` | An independent reviewer, after checking the actual patch and tests. |
| `export` | Local automation, after the independent approval. |

```sh
# Automated checks run before delivery.
python3 -B tools/patch-handoff/tools/guard.py check "$REVIEW_ID"

# A separate reviewer runs this after checking the exact diff and tests.
python3 -B tools/patch-handoff/tools/guard.py approve "$REVIEW_ID" --digest "$REVIEWED_DIGEST"

# An automated release handoff may export only an exact approved revision.
python3 -B tools/patch-handoff/tools/guard.py export "$REVIEW_ID" --output reviewed.patch
```

Use `set -e` or propagate each exit status. The repository's [GitHub Actions job](../.github/workflows/acceptance.yml) exercises the synthetic fixture. Team approvals, audit receipts and real source patches remain in the approved environment. Connect the target's own merge and release gates before a production rollout.

## 5. Share safely / 团队分享

Use the same [published repo](https://github.com/ETHAN3113X/patch-handoff) for public and team onboarding. Inside your team, share the guide and the accepted setup scope. Keep real receipts, credentials and customer material in team-approved storage.
