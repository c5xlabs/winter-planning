---
name: adoption-walkthrough
external: github:paul-gross/blizzard#2857
depends-on:
  - work-guidance
  - execution-guidance
---

# Prove workspace-to-delivery diagnosis through the installed context

Complete `product:workspace-participation`, `product:task-taxonomy`, and the integrated
`engineering:context-example-proof` through [the workspace adoption example](../spec.md#workspace-adoption-example) and
[the diagnosis walkthrough](../spec.md#diagnosis-walkthrough).

## Change

- Add a `fleet-cli:full` fixture that begins with the launcher, only the hub client, a workspace-owned binding and its
  eager-entry instruction, then follows the published topics to scoped chunk inspection and delivery evidence.
- Exercise the complete taxonomy, index aliases, context-versus-live-data separation, and missing-binding/missing-CLI
  setup paths across the installed artifact, rather than relying on source-tree imports.
- Link the adoption instructions and walkthrough from the product's existing operator documentation. Keep the binding
  and eager-entry example in `connection.md`; do not introduce a workspace topic or edit actual customer workspaces.

## Acceptance

- `fleet-cli:full` traverses root → connection → work/inspect → delivery through `winter hub context` and issues only
  the expected read-only requests to a controlled hub under the binding's explicit project/tenant scope, with no
  Blizzard development checkout.
- `fleet-cli:full` follows all addresses and aliases separately with each role installed alone. On a runner-only host,
  `winter runner context workers` and all onward navigation work without a hub client or lease; the same authored topics
  are available through `winter hub context` on a hub-only client.
- `fleet-cli:full` stops at the documented setup request for a missing binding or client; no localhost fallback,
  sibling-directory discovery, dependency installation, host control, or factory mutation occurs.
- `fleet-cli:full` distinguishes CLI guidance from remote-hub capabilities, participation from authority, and a prose
  binding from supported configuration; no credential is committed.
