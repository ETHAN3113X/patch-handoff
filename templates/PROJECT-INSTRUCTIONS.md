# Patch Handoff · Local Codex workflow

| Phase | Required check |
| --- | --- |
| Before editing | Use `security-and-hardening` to check scope, dependencies, privileges and outbound data. |
| After editing | Use `code-review-and-quality` to compare actual behavior, tests, lockfiles, permissions and outbound data. |
| Before delivery | Use a separate reviewer. Record approval only for the exact reviewed digest. |

Use Codex and review the installed project hooks normally in `/hooks`. Trusted hooks start checks automatically. For a synthetic test, run `python3 -B tools/patch-handoff/examples/acceptance.py`. Keep credentials and local receipts in the approved workspace. The target project's existing license is separate from the toolkit license.
