---
name: document-keys
external: github:c5xlabs/winter-fleet#3170
depends-on:
  - cli-login-code
  - runner-init-key
  - board-tenant-keys
  - board-approve-code
---

# Operator documentation for keys

Documents keys where operators and secret scanners look. Serves `engineering:key-recognizable`, whose prefix and pattern
have to be published, and `product:manage-keys`.

## Change

- `docs/deployment/human-auth.md` covers creating, installing, replacing, and revoking a key, approving a code, adding a
  runner host with a key, the credential order, and the scanner pattern. `docs/deployment/config-documents.md` and
  `docs/deployment/config-changes.md` cover the tenant's lifetime limit.
- The `connection` topic of `winter hub context` says how a machine without a browser gets access and how to name a key.
- Each says that the feature waits on its flag, until `turn-on-keys` removes that.

## Acceptance

- The operator docs' references resolve (`blizzard:docs-references`, `blizzard:pointer-check`,
  `blizzard:markdown-format`).
- The topic's commands parse against both the grammar and the role, and its catalog still validates
  (`fleet-cli:bootstrap`).
