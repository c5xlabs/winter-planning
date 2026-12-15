---
name: program-exchange
external: github:paul-gross/winter#820
depends-on:
  - plugin-declarations
code:
  - winter-workspace/crates/core/src/programs.rs::RunPrograms
  - winter-workspace/crates/core/src/programs.rs::OsPrograms
  - winter-workspace/crates/core/src/dashboard/programs.rs::NonInteractive
---

# Exchange one bounded request with an external program

Build the one-shot port in [Flows](../spec.md#flows) for `product:selection-actions` under
`engineering:external-code-boundary`, `engineering:process-execution` and `engineering:typed-outcomes`.

## Change

- Add the request/reply port, OS adapter and explicit wiring for background programs. Keep the existing ordinary
  dashboard calls noninteractive. Use literal argv, declared cwd and the invocation environment.
- Start dashboard background programs in a new session with no controlling terminal.
- Pump input and both outputs concurrently, enforcing size, timeout, cancellation, owned-group cleanup and typed
  outcomes without copying streams into dashboard diagnostics.

## Acceptance

- `workspace:unit-test`: scripted exchanges distinguish refusal, incomplete input, launch failure, timeout, excess
  bytes, cancellation and nonzero status. No failed action is retried.
- `workspace:component-test`: permitted isolated program fixtures prove exact argv, cwd, EOF and concurrent drains. Use
  the owned-child fixture for group cleanup, including held pipes. Follow `engineering:plugin-verification`.
- `workspace:component-test`: call the real `OsPrograms` exchange inside a `TempTree` with a pinned environment. Verify
  `Limit` when stdout exceeds the cap, `Deadline` when a child leaves a backed-up stdin unread, and `IncompleteInput`
  when it closes stdin early and exits 0. Use bounded readiness and cleanup for the owned fixture. Witness child and
  descendant teardown through the permitted wait and isolated FIFO checks. Use `workspace:manual-dashboard` with scratch
  stand-ins for any case the fixture rules cannot contain.
