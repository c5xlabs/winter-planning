---
name: service-up-command
external: github:paul-gross/winter#424
depends-on:
  - ownership
  - await-ready
  - os-provider-host
  - service-status-command
  - service-down-command
---

# The `service up` command, its `start` alias, and `--wait`

Adds `service up PATTERNS... [--wait] [--timeout SECONDS]` and `service start`, their rows of command-surface.md, over
`dispatch` with `Verb::Up` of [provider-contract.md](../spec/provider-contract.md): Implicit workspace start, Fan-out's
failure and not-made diagnostics, and Readiness through `await_ready` with `ReadyRule::Health`. Delivers the startup
bullets of `product:service-control-outcomes`, the wait and native-gate bullets of `product:truthful-service-readiness`,
the explicit-refusal bullet of `product:provider-binding`, since no backend flag passes through, and the `up` half of
`decision:running-environments/service-orchestration/fan-out-diagnostics`, under
`decision:running-environments/service-orchestration/readiness-enforcement`.

## Change

- `crates/core/src/commands/service/up.rs` registers `up` with required `PATTERNS`, `--wait`, and `--timeout`, a float
  defaulting to `120.0`; `start.rs` is its alias. The timeout is the `Verb::Up` budget and the wait's timeout. No other
  option is accepted, so a backend flag such as `--build` is the parser's unknown-option usage error, never passed to a
  provider.
- `services/commands.rs` gains `service_up`, re-exported on its `lib.rs` line. It runs `active` and builds the index
  once, with `ReadDeclared::Always` when `--wait` is given, else `WhenSeveral`; every dispatch and the wait take that
  one index, so a failed `declared` is warned about once. No active provider, `RemovedLayout`, or a collision ends it
  before any dispatch, the implicit `up workspace` included, with one diagnostic and `Refused`.
- `crates/core/src/commands/service/up.rs`'s one domain call is `service_up`, whose `ServiceEnd` it maps as
  `service-down-command` does.
- An interrupt during the implicit `up workspace` dispatch answers `Aborted`: no `alpha` dispatch runs and nothing is
  polled.
- When no pattern is `workspace` or starts with `workspace/`, `up workspace` is dispatched first, best effort, then the
  given patterns; both are attempted, and the exit is the first non-zero code, the workspace dispatch's first.
- Per dispatch: `NoProvider`, `DispatchError`, and `NoCell` through the renderer `service-status-command` adds, exit 1;
  one diagnostic per `Failed` or `Scope` cell; then, when a failure ended the fan-out before its last call, one
  diagnostic naming every `NotMade` call as `<provider> <target>`. Earlier starts are not rolled back.
- `--wait` runs only when every dispatch returned 0, over the given patterns alone, deferring the interrupt for the
  polling. `TimedOut`: one diagnostic carrying the timeout, the patterns, and each unhealthy service, absent service,
  and provider whose status failed, exit 1. `Interrupted`: `Termination::Interrupted`, exit 130.
- An interrupted dispatch, or `EnvError::Interrupted` from a scope's computation, ends as
  `Termination::Aborted { interrupted: true }`, exit 1, and no later dispatch or wait runs.
- No provision state is read; `up` is not gated on an earlier `provision`.
- `crates/core/topics/service/up.md`, listed in `service.md`; it states that `--wait` passes only when every selected
  service is observed and none is unhealthy, that a service with no probe is not held, and that a passed wait does not
  say the workload is prepared; and that a provider's native startup gate, such as a compose healthcheck dependency, is
  the provider's own and separate from `--wait`, which neither grants nor implies the other's guarantee.

## Acceptance

- Component tests through `InProcess`: `service up` with no pattern exits 2; `service up alpha --timeout x` exits 2;
  `service start alpha` over no provider configuration exits 1 naming the three paths.
- Unit tests of `service_up` over test implementations: `up alpha` records `up workspace` before `up alpha`;
  `up workspace/db alpha` records no implicit dispatch; a failing workspace start still dispatches `alpha` and exits
  with the workspace's code.
- A unit test: with three cells and the first failing, the failure diagnostic is followed by one naming the two calls
  not made; with the last failing, no not-made diagnostic is written.
- Unit tests of `--wait`: a failed dispatch runs no poll; a timed-out wait's diagnostic names the timeout, an unhealthy
  service, and an absent one, exit 1; an interrupted wait is exit 130; the implicit workspace dispatch's services are
  not waited for.
- A unit test: `Verb::Up`'s budget is 120 s by default and the given `--timeout` otherwise.
- Unit tests: `service_up` of `alpha` writes exactly one diagnostic and answers `Refused`, with an empty provider list
  and with two providers declaring `Env` `api`, and records no `up` call.
- A unit test: an interrupt noted during the implicit `up workspace` call answers `Aborted`, records no `alpha` call,
  and no `status` poll, `--wait` given.
- A component test through `InProcess`: `service up alpha --build` exits 2 with the usage error naming `--build`.
- A unit test: `up alpha --wait` with tmux's `declared` failing writes exactly one warning naming tmux across the
  implicit workspace dispatch, the `alpha` dispatch, and every poll.
- The topic coverage test passes with `service/up`.
- `cargo dev gate slice` exits 0.
