# Skill library · 两份上游 Skill

[Home](../README.md) · [Install](AGENT-INSTALL.md) · [Notices](../THIRD_PARTY_NOTICES.md)

| Before editing | Before delivery |
| --- | --- |
| **[security-and-hardening](../skills/security-and-hardening/SKILL.md)** | **[code-review-and-quality](../skills/code-review-and-quality/SKILL.md)** |
| Scope inputs, permissions, dependencies and external communication. | Inspect the actual diff, correctness, tests, structure, security and performance. |
| Give the author only what this task needs. | Use an independent reviewer and approve the exact revision. |

```mermaid
flowchart LR
    S["Security skill"] --> W["Scoped authoring"]
    W --> R["Review skill"]
    R --> D["Exact-patch decision"]
```

| Client | Explicit invocation |
| --- | --- |
| Codex | `$security-and-hardening` or `$code-review-and-quality` |
| Claude Code | `/security-and-hardening` or `/code-review-and-quality` |

The install utility verifies the [pinned manifest](../skills/UPSTREAM.json) and writes only to the chosen project. Both Skill trees are preserved as upstream work by Addy Osmani with their MIT notices. Curated by [ethan3113x](https://github.com/ETHAN3113X).
