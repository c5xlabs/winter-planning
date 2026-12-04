---
name: down
external: github:paul-gross/winter#460
depends-on:
  - target-resolution
  - process-table
---

# Stopping owned services and sessions

Adds Down of [stop-and-recovery.md](../spec/stop-and-recovery.md), whose `Whole` form is this provider's part of Destroy
integration. Delivers the partial-stop, whole-shutdown, missing-session, unsent-signal, unreadable-table,
unsupported-system, and ownership bullets of `product:tmux-owned-recovery`, and this provider's part of
`product:running-environments/resource-provisioning/destroy-stops-services`. Refusing an unmarked session and leaving a
foreign one are registered deviations under `decision:running-environments/provider-tmux/recovery-identity`. `down` does
not defer interrupts.

## Change

- `services/tmux/stop.rs` holds the flow, and `Tmux::down` calls it.
- By `Ownership`: `Absent` writes "no running session <name>" and is `Ok`; `Foreign` warns naming the session and its
  owner and is `Ok` without a signal or kill; `Unmarked` fails, ownership unproven, with Recovery's guidance.
- `Owned` with `Services`: each selected service whose pane is present, in declaration order, is terminated through its
  pane pid; a missing pane is skipped; the session and unselected panes stay; one notice "stopped <names, sorted> in
  <name>; session still running".
- `Owned` with `Whole`: every pane pid is terminated, then the session is killed; one notice "stopped services of
  <scope> (session <name>)".
- Each unsent signal is one warning, and the notice is still written. An `Inspection` failure fails the call, and with
  `Whole` the session is killed first. An `Unsupported` failure, `ProviderHost::os()` not being `"linux"`, leaves the
  session and fails naming that system and how to stop the processes by hand. A failed kill fails naming the session.
  tmux or pgrep missing fails.
- No suffix of an environment name authorizes a stop.

## Acceptance

- Unit tests through `Tmux::down` over a recording `RunPrograms`, a process-table double, and the in-memory host of
  `epic:running-environments/service-orchestration`: `Absent` writes the notice and records no kill; `Foreign` warns,
  signals nothing, and records no kill; `Unmarked` fails with the `kill-session` guidance and signals nothing.
- Unit tests: `down alpha/api` terminates only `api`'s pane pid and writes "stopped api in winter-alpha; session still
  running"; `down alpha` terminates every pane and then kills the session.
- Unit tests: an unsent signal is one warning and the call is `Ok`; `Inspection` with `Whole` kills the session, then
  fails; with the host's `os()` set to `macos`, `Unsupported` records no kill and fails naming `macos`; a session still
  listed after `kill-session` fails naming it.
- Unit tests: no `tmux` on `PATH` fails before any call and signals nothing; no `pgrep` on `PATH` fails `down alpha` as
  `Inspection`, after killing the session, and reports nothing stopped that was not checked.
- A unit test: `down alpha` of an `Absent` session, as destroy calls it, is `Ok` and writes nothing but the notice.
- `cargo dev gate slice` exits 0.

## Out of scope

- `env_state`: `module-scaffold`. The service stop of `ws destroy`, which calls this `down` through the dispatch:
  `epic:running-environments/resource-provisioning`.
