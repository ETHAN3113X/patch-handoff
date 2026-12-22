# Local AI handoff

| Phase | Required check |
| --- | --- |
| **Before writing** | Use `security-and-hardening` to check proposed scope, dependencies, privileges and outbound data. Start from a minimal local candidate. |
| **After writing** | Use `code-review-and-quality` to verify the change against the task. Compare tests, lockfiles, permissions and external data destinations. |
| **Before delivery** | Use a separate reviewer. Record approval only for the exact reviewed digest. The author must never approve their own patch. |

```sh
python3 -B tools/patch-handoff/examples/acceptance.py
```

For a real handoff, follow `tools/patch-handoff/docs/WORKFLOW.md`. Keep credentials, customer data and audit receipts local. Get project-specific permission before adding hooks, publishing or changing existing licenses.
