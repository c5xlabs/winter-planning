---
name: tmux-provider
external: github:paul-gross/winter#465
depends-on:
  - capture-writer
  - dependency-waits
  - startup-retries
  - down
  - restart
  - status
  - logs
  - doctor-checks
---

# Adding the tmux provider to the built-in set

The closing step of `decision:running-environments/service-orchestration/provider-landing`: `builtin()` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Provider set, gains `Box::new(Tmux)` as its last entry, so Activation makes the provider active when
`<root>/.winter/config/service-tmux/config.toml` exists and every `service` command and the dispatch reach it. Proves
the provider end to end through the `service` commands against stub `tmux`, `pgrep`, and `ps` programs, under the tests
row of [sessions-and-launch.md](../spec/sessions-and-launch.md), System. Delivers the no-Python and attach bullets of
`product:tmux-terminal-services`, `decision:running-environments/provider-tmux/no-entry-points`, and command-level
evidence of every requirement the earlier slices delivered through `ServiceProvider`.

## Change

- `builtin()` answers `Tmux` last; no action answers the not-built failure any longer.
- Component tests in `crates/core/tests/service_tmux.rs` through `InProcess`, each over an isolated tree whose
  `bin/tmux`, `bin/pgrep`, and `bin/ps` are stub shell scripts that record their argv and environment under `calls/` and
  answer the output a test gives them per subcommand
  ([test-harness.md](../../../../delivered/parallel-workspaces/component-runtime/spec/test-harness.md), The isolated
  tree). No test starts tmux or signals a process.
- No other production code changes.

## Acceptance

- Unit tests: `builtin()` holds exactly one provider whose `backend` is `Tmux`, after every other entry; `active` over a
  tree with `service-tmux/config.toml` answers it, and over one without it does not.
- `service up workspace` of a file-mode and a pane-mode workspace service records, in order, `list-sessions`,
  `new-session` with both `set-option` markers, `list-panes`, and one `send-keys` per service, the file-mode line piping
  through `service tmux-log-writer`; it exits 0, and stdout holds only the command's own result.
- A feature-scope `service up alpha` of a recorded env records a `send-keys` line holding `winter env 'alpha' --resolve`
  and no stale `WINTER_ENV` of the caller in the stub's recorded environment; afterwards `<root>/alpha` holds no file or
  link the provider wrote but `.winter/logs/`, and no `up`, `down`, `status`, or `restart` entry.
- `service status workspace --json`, with the stubs answering an owned session whose pane has a child, reports both
  services `running` with their `<session>:<w>.<p>` handles; `service logs workspace/api` prints the timestamped entries
  of a log file the fixture wrote at `<root>/.winter/logs/api.log`.
- `service restart workspace/api`, with the `pgrep` stub answering exit 1, no children, so the OS host signals no pid,
  records the `pgrep` walk and one `send-keys` of the same line; `service down workspace` records
  `kill-session -t =<prefix>-workspace:` and exits 0, and a second run with the stub answering no server exits 0.
- With the stub answering an unmarked session of the expected name, `service up workspace` and `service down workspace`
  exit 1 and record no `new-session`, `send-keys`, or `kill-session`; with it answering `winter-alpha` marked by this
  workspace and `a` a recorded env, `service down a` records `list-sessions` and no call naming `winter-alpha`, writes
  "no running session winter-a", and exits 0.
- A unit test over a recording `RunPrograms`: an `up`, `status`, `restart`, `logs`, and `down` of one scope start only
  tmux, `/bin/sh`, the layout hook, `pgrep`, `ps`, and `winter`, and no Python.
- `cargo dev gate full` exits 0.

## Out of scope

- A run against a real tmux server: `workspace:manual-tmux`, in `guidance-and-manual-check`.
- The tmux checks reached through `winter doctor`: `epic:agent-ready-operation/workspace-diagnostics`.
- The service stop of `ws destroy` as a command: `epic:running-environments/resource-provisioning`.
- Routing beside a second active provider: the dispatch's, proved by `epic:running-environments/service-orchestration`.
