# Patch Handoff · Codex entry point

[Quick start](README.md#quick-start) · [Install guide](docs/AGENT-INSTALL.md) · [Workflow](docs/WORKFLOW.md)

| Role | Start here |
| --- | --- |
| **Author** | In Codex, use [security-and-hardening](skills/security-and-hardening/SKILL.md) to assess implementation risk and scope. |
| **Independent reviewer** | Use [code-review-and-quality](skills/code-review-and-quality/SKILL.md) to inspect the actual diff and evidence. |
| **Operator** | Run the synthetic example before installing anything in a target project. |

## Start locally

```sh
python3 -B examples/acceptance.py
```

The optional `--mac` run needs an existing Apple toolchain and verifies a synthetic build with local ad-hoc signing.

## Codex installation

1. Confirm the target project and preview from a Codex tool session with `python3 -B tools/install.py --target "/path/to/project" --dry-run`.
2. If installation is requested and the preview is clear, use the same command without `--dry-run`. Use a clean project or reconcile conflicts by review.
3. Open a new Codex session for that project, review and trust its hooks normally. The trusted hooks run automatically and keep receipts local.

## Review boundary

- Use minimal inputs and preflight the candidate before author access. Keep real credentials and private receipts in the approved environment.
- Use a separate reviewer and approve only the exact diff. Local hook checks do not grant approval.
- The demo exports a patch. Real merge, build and publish actions depend on the target's authorized workflow.
- Use Codex to operate the kit. [MITNC-1.0](LICENSE) covers the original work. The bundled Skills retain their original MIT licenses.
