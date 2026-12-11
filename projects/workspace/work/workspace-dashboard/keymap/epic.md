---
epic: workspace-dashboard/keymap
refinement: final
status: in-progress
external: github:paul-gross/winter#773
---

# Drive the dashboard with your own keys

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer who lives in a terminal already has keyboard habits from their editor and multiplexer, and a dashboard with
fixed keys fights them on every keystroke. Letting them rebind keys brings its own risk: one mistyped binding or two
actions claiming the same key can leave the dashboard unusable, or with no way out short of killing the terminal.

## The outcome

The engineer binds the dashboard's named actions to the keys, modifiers, leader keys, and multi-key sequences they
already use. A binding that cannot work is explained without throwing away the rest of their keymap, and quitting always
works.

## Depends on

- `epic:workspace-dashboard/overview`
