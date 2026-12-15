---
name: focus-bindings
external: github:paul-gross/winter#821
depends-on:
  - selection-context
  - epic:workspace-dashboard/keymap
code:
  - winter-workspace/crates/core/src/dashboard/keymap.rs::Keymap
  - winter-workspace/crates/core/src/dashboard/keys.rs::KeyDispatch
  - winter-workspace/crates/core/src/dashboard/keys.rs::Fed
---

# Resolve dynamic action handles in the focused area

Implement the key rules in [Interfaces](../spec.md#interfaces) for `product:selection-actions` and
`product:plugin-migration`, building on `product:workspace-dashboard/keymap/dashboard-keyboard-control`.

## Change

- Compile namespaced overrides and declared keys against each eligible focus. Preserve native bindings, report overlaps
  only where active and retain usable defaults after an invalid override.
- Resolve plugin handles through both key feeds and timeouts. Expose effective labels, prefix continuations and conflict
  reports to the session. Keep undispatchable actions out of the live keymap.

## Acceptance

- `workspace:unit-test`: verify `o` in two areas, disjoint reuse, an overlap confined to one area, a native collision,
  an unknown legacy id and an invalid override. Other keys and hard exits still work.
- `workspace:unit-test`: with scripted time exercise `y`, `yp`, mismatch and timeout, including a selection change
  before expiry. No action follows the cursor to a different target.
- `workspace:manual-dashboard`: use scratch declarations with conflicts and prefix sequences. Verify native navigation
  and quit keys still work on a real terminal and the undispatchable plugin keys do not launch a program.
