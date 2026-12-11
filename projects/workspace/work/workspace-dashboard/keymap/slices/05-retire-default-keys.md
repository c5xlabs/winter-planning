---
name: retire-default-keys
external: github:paul-gross/winter#778
depends-on:
  - session-keymap
---

# Remove `DefaultKeys`

The closing step of replacing the session's dispatch: [dispatch.md](../spec/dispatch.md), System, removes `DefaultKeys`
from `dashboard/keys.rs` once `Keymap` is the session's `KeyDispatch`. `KeyDispatch`, `Fed`, `ActionId`, and `Native`
stay where runtime.md declares them. Nothing outside the library named `DefaultKeys`, so nothing breaks.

## Change

- `dashboard/keys.rs` loses `DefaultKeys`, its `KeyDispatch` impl, and the dead-code allowance `session-keymap` put on
  it; the Lint attributes paragraph of `context/standards/rust.md` loses the sentence naming that allowance.
- Every test that dispatched through `DefaultKeys` builds `Keymap::build` of the `Keybindings` an absent `[keybindings]`
  table loads (leader `\`, `timeoutlen` 1000, no bindings, the defaults of the `keybindings` rows of
  [configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md),
  Tables), whose bindings are each action's default.
- The `dashboard/keys.rs` row of `context/architecture/structure.md` no longer names `DefaultKeys`.

## Acceptance

- A unit test per screen kind in the build: the footer a screen test expected under `DefaultKeys` (its own_footer, then
  the natives filtered on own keys, taken keys, handled actions, and Ctrl+C and Ctrl+Q) is the footer it gets over the
  default `Keymap`, unchanged.
- `cargo test -p winter-workspace-dev` passes.
- `cargo dev gate slice` exits 0: the build compiles with `DefaultKeys` gone, so nothing names it, and no dead-code
  allowance remains on `dashboard/keys.rs`.
