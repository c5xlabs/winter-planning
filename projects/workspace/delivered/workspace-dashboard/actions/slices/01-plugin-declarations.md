---
name: plugin-declarations
external: github:paul-gross/winter#817
depends-on:
  - epic:agent-ready-operation/executable-extensions
---

# Decode versioned plugin declarations

Build [Interfaces](../spec.md#interfaces) for `product:plugin-migration` under `engineering:toml-library` and
`decision:workspace-dashboard/plugin-rollout` and `decision:workspace-dashboard/plugin-protocol`.

## Change

- Decode the manifest envelope, action metadata, scopes, launch mode and argument vector as data. Return valid records
  and typed local failures, without launching programs or registering keys.
- Treat kinds not yet supported as unavailable. Keep prerequisite-bearing actions inert until their observer can be
  resolved, including when a newer author supplies a field this host does not know.

## Acceptance

- `workspace:unit-test`: parse the Neovim example and reject an invalid version, empty executable or duplicate id at the
  specified boundary. A mixed manifest preserves an independent action but never promotes a dependent one.
- `workspace:unit-test`: errors identify the item without echoing the command or treating a title as an owner.
