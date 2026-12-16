---
name: source-registry
external: github:paul-gross/winter#818
depends-on:
  - plugin-declarations
  - epic:workspace-dashboard/overview
code:
  - winter-workspace/crates/core/src/extensions.rs::adopts
  - winter-workspace/crates/core/src/dashboard.rs::open_session
  - winter-workspace/crates/core/src/dashboard/history.rs::HistoryScreen
---

# Resolve launch sources and show the plugin inventory

Implement [System](../spec.md#system) for `product:plugin-shortcuts` and `product:plugin-migration` under
`decision:workspace-dashboard/plugin-sources` and `decision:workspace-dashboard/freshness-boundary`.

## Change

- Resolve personal, workspace and adopted extension declarations once. Bind enabled owners to canonical directories,
  reject collisions and recheck the registered source before launch.
- Add the Diagnostics inventory with source, enablement and migration reasons. Point to `context dashboard` and replace
  its silent-ignore guidance with the five legacy cases. Expose no executable shortcut until dispatch works.

## Acceptance

- `workspace:component-test`: two isolated workspaces share a personal source; a grant, symlink change, duplicate,
  missing home or malformed file cannot enable another source. Legacy Python entry points are never imported.
- `workspace:unit-test`: cover adoption modes and membership, including project source versus worktree. In a scripted
  dashboard `p` and Esc preserve history; refresh cannot install a new registration or start a program.
- `workspace:manual-dashboard`: in the scratch workspace with a temporary home, open and close the plugin inventory with
  `p` and Esc. Check source and rejection labels, preserved history, and that no plugin starts on open or refresh.
