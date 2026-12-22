# Agent and team installation / AI 与团队安装

## 1. Run the local example / 先跑本机示例

Open this repository as the working directory. Codex can read the root [AGENTS.md](../AGENTS.md). The root [CLAUDE.md](../CLAUDE.md) imports the same instructions for Claude Code. Start with the synthetic acceptance script before trying a company or client repository. [Codex project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Claude Code project memory](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools)

```sh
git clone https://github.com/ETHAN3113X/patch-handoff.git
cd patch-handoff
python3 -B examples/acceptance.py
```

For an existing clean checkout, use `git pull --ff-only` to refresh the local kit. The installer does not silently replace previously installed project Skills. Compare and review differences before updating an existing installation.

## 2. Install into a specific project / 安装到指定项目

Use an approved local project path. Preview first. Use the second command when the target and plan match the operator's request.

```sh
python3 -B tools/install.py --target "/path/to/project" --agent both --dry-run
python3 -B tools/install.py --target "/path/to/project" --agent both
```

Choose `codex` or `claude-code` for a single client. The installer verifies the two Skill trees against the included pinned manifest. It writes project-specific Skills to `.agents/skills/` for Codex and `.claude/skills/` for Claude Code. Identical installs are reused. Conflicts stop the install. [Official project discovery paths](https://developers.openai.com/api/reference/cli) · [Claude Code skills](https://code.claude.com/docs/en/skills)

The reference runner and guides go in `tools/patch-handoff/`. The default install leaves project instructions, hooks, client configuration and licenses intact. The installer uses local files and makes no model calls.

To opt into project-only activation in a new workspace, append `--activate` to the preview and install commands. It creates only missing instruction files for the selected clients. If a project already has different instructions, install without that option and review the [workflow template](../templates/PROJECT-INSTRUCTIONS.md) against the project's existing rules.

## 3. Run in the destination / 在目标项目验收

From the destination project root:

```sh
python3 -B tools/patch-handoff/examples/acceptance.py
```

Start a new agent session for Skill discovery. If this is a new pilot, the first task should use a synthetic candidate. A short starting prompt:

> Read the project instructions and installed Skill summaries. Run the Patch Handoff synthetic acceptance. Show which cases passed and propose the scopes for a test handoff. Keep the work local.

For a real handoff, follow [WORKFLOW.md](WORKFLOW.md). The synthetic gate exports the approved patch. A project owner still needs to connect the target's real merge and release paths and verify any native hooks with the target versions.

For explicit Skill activation, use `$security-and-hardening` and `$code-review-and-quality` in Codex, or `/security-and-hardening` and `/code-review-and-quality` in Claude Code. Automatic selection depends on the active instructions and client. [Codex Agent Skills](https://learn.chatgpt.com/docs/agent-configuration/skills) · [Claude Code skills](https://code.claude.com/docs/en/skills)

## 4. Terminal automation / 终端自动化

The [included GitHub Actions job](../.github/workflows/acceptance.yml) runs synthetic tests on main pushes and pull requests. It needs no model key and uploads no audit artifact. For a project on the local workstation, keep the candidate and its private receipts on the same machine and use these exit-code checks:

```sh
# Local scan. A nonzero exit stops the runner.
python3 -B tools/patch-handoff/tools/guard.py check "$REVIEW_ID"

# Separate reviewer step, after independently checking the actual diff and tests.
python3 -B tools/patch-handoff/tools/guard.py approve "$REVIEW_ID" --digest "$REVIEWED_DIGEST"

# Local automation runs this before the repository's real merge or release gate.
python3 -B tools/patch-handoff/tools/guard.py export "$REVIEW_ID" --output reviewed.patch
```

Use a shell with `set -e` or propagate each exit code in your runner. Run approval as a separate reviewer action. The GitHub Actions job validates the synthetic example and does not replace the target repository's production merge gate.

## 5. Share safely / 团队分享

Use the same published repository URL for public and internal audiences. Keep actual audit receipts, tokens, client assets and private project state in the team's approved workspace. This guide applies to the public reference kit and does not approve deployment to a company project.
