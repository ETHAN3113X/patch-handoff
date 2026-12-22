# From AI draft to reviewed delivery

[Home](../README.md) · [Install](AGENT-INSTALL.md) · [Minimum context](MINIMUM-CONTEXT.md)

```mermaid
sequenceDiagram
    participant O as Local operator
    participant A as Author agent
    participant R as Independent reviewer
    O->>O: Preflight and snapshot the candidate
    O->>A: Provide approved input and edit scope
    A-->>R: Hand off candidate changes
    R->>R: Read exact diff and verify behavior
    R-->>O: Approve the exact digest
    O->>O: Recheck before export or packaging
```

## 1. Before the author opens the candidate

| Keep on the operator side | Give to the author when needed |
| --- | --- |
| Primary working tree, receipts, credentials and production files | An isolated copy with approved source and synthetic examples |
| Authority to approve, merge and package | A list of permitted edits, expected behavior and restricted operations |

The preflight records what it scanned, hashed or skipped. It refuses unexpected startup config, install trees and certain sensitive files in the candidate. Use the [minimum context templates](MINIMUM-CONTEXT.md) when a model can be given less.

```sh
python3 tools/guard.py begin "$TRUSTED_PROJECT" --candidate "$CANDIDATE"
```

## 2. Audit and independently review

In an integrated repository, lifecycle hooks can make a baseline, observe attempts and reconcile at handoff. Native hooks require approval and testing in each target client. [Claude Code hooks](https://code.claude.com/docs/en/hooks) · [Codex hooks](https://learn.chatgpt.com/docs/hooks)

```sh
python3 tools/guard.py check "$REVIEW_ID"
python3 tools/guard.py diff "$REVIEW_ID"
python3 tools/guard.py approve "$REVIEW_ID" --digest "$REVIEWED_DIGEST"
python3 tools/guard.py export "$REVIEW_ID" --output reviewed.patch
```

| Review surface | Question |
| --- | --- |
| Tests | Do the original assertions still check the intended behavior? |
| Dependencies | Which manifest, lockfile or install command changed, and why? |
| Permissions | Did the patch expand who or what can perform a sensitive action? |
| Data flow | What could leave the process, through which destination, and was that approved? |

Approval belongs to the reviewer. Export checks the original digest again. For production, connect that decision to the real protected merge path and its reviewer identity.

## 3. Verify the build and package

The macOS example creates an app and helper from approved synthetic inputs, records both products and verifies the pair before ad-hoc packaging. Use a clean build, record both artifacts and recheck before executing or signing them. Product teams choose their own controlled builder, dependency lock and release authority.

> [!NOTE]
> Text rules and digest checks have separate jobs. Rules flag review leads. Digests confirm whether bytes match the reviewed inputs or build. Runtime behavior, reviewer identity and cross-machine reproducibility need their own evidence.
