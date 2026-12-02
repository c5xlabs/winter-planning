---
name: service-down-command
external: github:paul-gross/winter#423
depends-on:
  - ownership
  - os-provider-host
  - service-status-command
---

# The `service down` command and its `stop` alias

Adds `service down PATTERNS...` and `service stop`, their rows of command-surface.md, over `dispatch` with `Verb::Down`
of [provider-contract.md](../spec/provider-contract.md), Fan-out: every cell call made whatever the earlier ones
returned, one diagnostic per failed call, the first failure's code as the exit, and an interrupt ended as aborted. A
feature pattern never selects `workspace`, so shared services stop only when `workspace` is named. Delivers the shutdown
bullets of `product:service-control-outcomes`, the explicit-target bullet of `product:precise-service-selection` for
`down`, and the `down` half of `decision:running-environments/service-orchestration/fan-out-diagnostics`.

## Change

- `services/commands.rs` gains `service_down`, re-exported on its `lib.rs` line: it runs `active`, builds the index once
  with `ReadDeclared::WhenSeveral`, calls `dispatch`, and writes every diagnostic below.
- `crates/core/src/commands/service/down.rs` registers `down` with required `PATTERNS`; `stop.rs` is its alias. Its one
  domain call is `service_down`, whose `ServiceEnd` it maps as `service-status-command` does, `Aborted` to
  `Termination::Aborted { interrupted: true }`.
- No active provider and a `DispatchError`: one diagnostic through the renderer `service-status-command` adds; `NoCell`:
  one diagnostic naming the patterns, which this slice adds to that renderer as its first caller; each `Refused`, no
  provider action called.
- An env that exists only as a directory is stopped with the three variables, after `dispatch`'s one warning that its
  index and port base are unknown; the warning fails nothing.
- `Ran`: one diagnostic per `Failed` or `Scope` cell, in cell order, through the rendering `service-status-command`
  adds; the exit is `Termination::Provider` with the first failure's code, a `Scope` cell counting as 1, else success.
- `interrupted`: `Termination::Aborted { interrupted: true }`, exit 1, after the failure diagnostics of the calls made.
- A call that succeeded prints nothing of the binary's own; the backend's own lines reach stderr only (Backend output).
- `crates/core/topics/service/down.md`, listed in `service.md`.

## Acceptance

- Component tests through `InProcess`: `service down` with no pattern is a usage error, exit 2; `service stop alpha`
  over no provider configuration exits 1 naming the three paths.
- A unit test of the renderer: `NoCell` for `ghost` and `x/y` names both patterns.
- Unit tests of `service_down` over a test implementation: two failing calls give two diagnostics in cell order and the
  first one's code; `down ghost` gives the no-cell diagnostic naming `ghost` and records no call; an interrupted
  dispatch ends `Aborted { interrupted: true }`.
- A unit test: `down '*'` records no `workspace` call.
- A unit test: `down gamma`, `<root>/gamma` an unrecorded directory, makes the call, writes the one warning naming
  `gamma`, and exits 0.
- The topic coverage test passes with `service/down`.
- `cargo dev gate slice` exits 0.
