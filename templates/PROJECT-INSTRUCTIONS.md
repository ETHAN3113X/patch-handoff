# Local AI handoff

- Before editing, use `security-and-hardening` to check proposed scope, dependencies, privileges and outbound data. Start from a minimal local candidate.
- After editing, use `code-review-and-quality` to verify the change against the task. Compare tests, lockfiles, permissions and external destinations.
- Use a separate reviewer. Record approval only for the exact reviewed digest. The author must never approve their own patch.
- Run the installed offline example with `python3 -B tools/patch-handoff/examples/acceptance.py`. For a real handoff, follow `tools/patch-handoff/docs/WORKFLOW.md`.
- Keep credentials, customer data and audit receipts local. Get project-specific permission before adding hooks, publishing or changing existing licenses.
