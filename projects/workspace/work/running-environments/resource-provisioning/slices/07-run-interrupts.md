---
name: run-interrupts
external: github:paul-gross/winter#438
depends-on:
  - phase-execution
---

# Closing a run after an interrupt

Adds [execution.md](../spec/execution.md), Interrupts, to `execute::run`: `pending()` of the invocation's `Interrupts`
read after each command, lookup, and service-check call returns; once it is true nothing later starts, the running
handler's `HandlerResult` and its phase's `Finished` with `stop` `Interrupted` are written, each later phase is written
as `NotAttempted::Interrupted`, and `run` answers `Executed::Interrupted`. The command itself gets the terminal's SIGINT
through the binary's process group, and the binary sends it nothing. Delivers the cancellation half of the environment
bullet and the early-stop closing outcome of `product:preparation-partial-results`, under
`decision:running-environments/resource-provisioning/interrupt-closing-outcome`, a registered deviation.

## Change

- `execute::run` reads `pending()` after each command and after `Scopes::launch`; while it is false nothing changes. A
  check ending `CheckFailure::Interrupted` takes this path once `required-service-check` lands.
- On a pending interrupt: the `HandlerResult` of the running handler with the runs it made; `Finished` with `aborted` at
  the running stage under apply, `error` otherwise, and `stop` `Interrupted`; `Started` and `Finished` of each later
  phase with `NotAttempted::Interrupted`; then the missing environments, as execution.md, Missing environments, gives.
- A scope whose `compute` answers `EnvError::Interrupted` is no precondition failure: it is the interrupt.
- The defer around a run is `provision::run`'s, which lands with `provision-commands`; `ws destroy`'s teardown does not
  defer, so this path is never reached there.

## Acceptance

- Unit tests over an `Interrupts` the test builds itself, deferred as `provision::run` will defer it, with a recording
  program port that calls `note()` when the first command ends: the second command never starts; the events end with
  that handler's `handler_result` holding one run, `finished` with `stop` kind `interrupted`, and a `started` and
  `finished` pair per later phase with kind `not_attempted`; `run` answers `Interrupted`.
- A unit test: under apply the interrupted phase's status is `aborted` with `aborted_at` its stage; under destroy it is
  `error`.
- A unit test: a lookup answering `EnvError::Interrupted` ends the run as an interrupt, with no `precondition` stop.
- A unit test: with a missing env in `Plan.missing`, its pair is still written after an interrupt.
- `cargo dev gate slice` exits 0.
