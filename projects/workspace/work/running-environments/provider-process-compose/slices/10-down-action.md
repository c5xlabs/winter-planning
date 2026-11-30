---
name: down-action
external: github:paul-gross/winter#490
depends-on:
  - declaration-loader
  - socket-and-lock
  - supervisor-calls
  - stale-recovery
---

# `down`: whole and partial stop, and stop without the supervisor

Adds the provider's `down` of [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md): Down and its Selection
rows, through the lock-or-warn entry of `socket-and-lock` for Unlocked actions. `ServiceProvider::down` calls it.
Delivers the shutdown, absent-instance, missing-binary, and outliving-root bullets of `product:process-compose-recovery`
and the `down` half of `product:precise-service-selection`, under
`decision:running-environments/provider-process-compose/reference-corrections`, which registers here that a pattern
`down` resolves against declared services and that a `down` without the binary reaps a dead daemon and names what it
left.

## Change

- `lifecycle::down(call, target, env)`: no root and no socket file writes one warning and is `Ok`; otherwise
  `lock_or_unlocked`. No socket file and no state writes one warning and is `Ok`.
- A socket file with `process-compose` not on `PATH`: a recorded session whose leader is dead is reaped and both files
  are removed, on Linux; on another system `RecoveryUnsupported`; a live leader, or no state, is `BinaryMissing` naming
  the scope and socket left running, with nothing signalled.
- Otherwise `inspect`: `Absent` or `Stale` recovers and is `Ok`; `Malformed` is `PcFailure::Malformed`.
- A whole-scope `down`, no service segment or `*`, reads no declaration: the supervisor's `down`, a failure being
  `PcFailure::Call` with state kept; a dead recorded leader reaped; then both files removed.
- A pattern `down` loads the declarations, resolves the glob against declared names (`NoMatch` when none), keeps those
  the live instance lists in list order (`NoLiveMatch` when none), and stops each, the first failure ending the action.
- Every supervisor call carries `CallEnvironment::Launch(env)`. `PcFailure` gains `NoLiveMatch`, and `Declarations`,
  `NoMatch`, and `Malformed` where it lacks them, with `Declarations`' payloads `pub` and re-exported as `fresh-start`
  gives them.

## Acceptance

- Unit tests through `ServiceProvider` with a recording program port and the in-memory host of
  `epic:running-environments/service-orchestration`: a whole-scope `down` of a live instance calls `down` with the
  launch environment and removes the socket file and `state.json`; a declaration file that fails to load does not stop
  it.
- Unit tests: `down alpha/api*` on a live instance listing `api`, `api-worker`, and an undeclared `api-old` stops `api`
  and `api-worker` only; a pattern no declared name matches is `NoMatch`; a declared name the instance does not list is
  `NoLiveMatch`; a stop that fails ends the action before the next name.
- Unit tests without `process-compose` on `PATH`: a dead recorded leader is reaped and both files removed; a live one is
  `BinaryMissing` naming the scope and the socket, with nothing signalled; no state is `BinaryMissing` with the socket
  kept.
- Unit tests: no root and no socket is `Ok` with one warning; no root with a fallback socket writes the unlocked warning
  of `lock_or_unlocked`, and its missing `state.json` signals nothing.
- `cargo dev gate slice` exits 0.
