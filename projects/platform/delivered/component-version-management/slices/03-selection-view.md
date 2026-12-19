---
name: selection-view
external: github:c5xlabs/winter#84
depends-on:
  - epic:launcher-shim
---

# Read selections and defaults from one view

Build `ViewFiles` and `RoleView` from [Domain](../spec.md#domain) for `product:current-component` and
`product:component-inventory`. Under `engineering:selection-view`, the shim owns precedence even when a report needs the
user default that lost.

## Change

- Wrap `ConfigFiles` with a per-observation map of bytes, absence and errors. Allow a locked caller to supply the user
  file's observed contents. Discard the view between observations.
- Resolve the effective selection with `dispatch::resolve`. Read the independent default with `Search::user_default`
  only when requested. Retain both results, including the source of an error.
- Expose the read view to the platform facade and harness without changing any route or acquiring a lock.

## Acceptance

- A changing file double is read once per path across all roles, including missing and failed reads. A seeded user file
  is not reread, and a new observation sees a later edit: `winter:component-test`.
- A Workspace pin, conflicting ancestor files and a hidden user default yield the shim's winner and source and the
  distinct default. A pin bypasses a malformed default on an effective-only read: `winter:component-test`.
- Only `NoSelection` becomes absence. Invalid or unreadable inputs retain the failing file; empty roots stay empty and
  the view needs no install, process or write port: `winter:component-test`.
