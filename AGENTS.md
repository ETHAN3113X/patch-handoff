# Patch Handoff · Agent entry point

[Quick start](README.md#quick-start) · [Install guide](docs/AGENT-INSTALL.md) · [Workflow](docs/WORKFLOW.md)

| Role | Start here |
| --- | --- |
| **Author** | Read [security-and-hardening](skills/security-and-hardening/SKILL.md) before assessing implementation risk or selecting external tools. |
| **Independent reviewer** | Read [code-review-and-quality](skills/code-review-and-quality/SKILL.md), then check the actual diff and evidence. |
| **Operator** | Run the synthetic example before installing anything in a target project. |

## Start locally

```sh
python3 -B examples/acceptance.py
```

This repository is a public reference implementation with synthetic examples. The optional `--mac` run needs an existing Apple toolchain and tests synthetic builds and ad-hoc signing.

## Install only when requested

1. Confirm the target project and agent. Preview with `python3 -B tools/install.py --target "/path/to/project" --agent both --dry-run`.
2. If installation is requested and the preview is clear, use the same command without `--dry-run`. For one client, choose `--agent codex` or `--agent claude-code`.
3. Run `python3 -B tools/patch-handoff/examples/acceptance.py` from the destination. Preserve conflicting local Skills and instructions. Follow the target project's existing governance.

## Review boundary

- Keep authors in a minimal candidate. Run preflight before agent use.
- Send only approved inputs. Keep private source, credentials and receipts in the approved environment.
- Approve the exact diff after independent review. Keep approval separate from the author.
- The demo exports a patch. Real merge, build and publish actions depend on the target's authorized workflow.
- The installer works at project scope. Native hooks and the [MITNC publication decision](docs/MITNC.md) are separate project choices.
