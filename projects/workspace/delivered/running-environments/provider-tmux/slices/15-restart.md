---
name: restart
external: github:paul-gross/winter#461
depends-on:
  - launch-environment
  - target-resolution
  - process-table
---

# Restarting selected services in their panes

Adds Restart of [stop-and-recovery.md](../spec/stop-and-recovery.md): every selected scope is checked before any signal,
then each selected service's pane is terminated and sent the same line `up` builds. Delivers the partial-restart bullet
of `product:tmux-owned-recovery` and the preflight-before-mutation bullet of `product:tmux-launch-behavior` for
`restart`. Keeping a file-mode service's capture across a restart is a registered deviation under
`decision:running-environments/provider-tmux/log-mode-support`; the pane's own `winter env <scope> --resolve` refreshes
scope values under `decision:running-environments/scope-environment/lookup-execution-policy`. `restart` does not defer
interrupts.

## Change

- `services/tmux/restart.rs` holds the flow, and `Tmux::restart` calls it.
- Step 1 resolves the patterns with `target-resolution`; a pattern selecting nothing fails, nothing restarted.
- Step 2, every selected scope, `workspace` first, before any signal: the session must be `Owned`, else a failure for
  that scope (`Absent` "no running session <name>", `Foreign`, or `Unmarked`); Launch preflight, with `S` from the scope
  source with `--resolve` when a selected service has a non-empty `[env]`; every selected pane present, else a failure
  naming `<w>.<p>`, the service, and the session. Any scope failing is one failure naming each; nothing is terminated or
  sent.
- Step 3, per scope and service in selection order: terminate its pane; on `Terminated`, one warning per unsent signal,
  send its line, and one notice `restarted <name> in <session>:<w>.<p>`; a `TerminationFailure`, `Unsupported` when
  `ProviderHost::os()` is not `"linux"`, is recorded and the line not sent.
- Step 4 fails naming each recorded service and its failure; the others stay restarted.
- No dependency wait, startup retry, or hook runs.

## Acceptance

- Unit tests through `Tmux::restart` over a recording `RunPrograms`, a process-table double, and the in-memory host of
  `epic:running-environments/service-orchestration`: `restart alpha/api workspace/db` terminates and sends
  `workspace/db` first, then `alpha/api`, each with the line `up` builds, the writer included, and writes its notice.
- Unit tests: with `alpha` `Absent` and `beta` `Owned`, one failure names `alpha`, and nothing in `beta` is terminated
  or sent; a missing pane fails naming `<w>.<p>`, the service, and the session before any signal.
- Unit tests: the scope source runs once per scope when a selected service has `[env]`, and not otherwise.
- A unit test: with the host's `os()` set to `macos`, `Unsupported` for one service leaves its line unsent, restarts the
  other, and fails naming the first.
- `cargo dev gate slice` exits 0.
