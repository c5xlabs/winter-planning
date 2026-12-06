---
name: supervisor-guidance
external: github:paul-gross/winter#496
depends-on:
  - provider-wiring
---

# Agent guidance and the real-supervisor exercise

Adds the process-compose provider to the `setup/service-orchestration` topic, which
`epic:running-environments/service-orchestration` adds under the Setup topics of
`epic:agent-ready-operation/context-navigation`, so an agent configuring services learns what this provider honours
before it starts one. Delivers the discoverability that `product:process-compose-feature-limits` requires of
declarations, restart precedence, the supervisor version, the endpoint limit, and the platform, and the
restart-truncation and rotation guarantees of `product:process-compose-observation`, under
`decision:running-environments/provider-process-compose/portable-declarations`,
`decision:running-environments/provider-process-compose/supervisor-compatibility`, and
`decision:running-environments/provider-process-compose/recovery-platforms`. No test may start `process-compose`
(`winter-workspace`'s `AGENTS.md`, Standing rules), so it also adds a manual method that checks the supervisor behaviour
the spec records as observed on process-compose 1.122.0.

## Change

- `crates/core/topics/setup/service-orchestration.md` gains a process-compose section stating, from
  [declarations.md](../spec/declarations.md), [supervisor-config.md](../spec/supervisor-config.md),
  [instances.md](../spec/instances.md), [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md), and
  [observation-and-logs.md](../spec/observation-and-logs.md), each with the decision it follows:
  - the configuration file `.winter/config/service-process-compose/config.toml`, with no `config.local.toml` overlay;
  - which `[[service]]` keys are honoured, which are refused at load (a blank `cmd`, a `log` or `uptime` probe, a
    cross-scope `depends_on`, an env key that is not a shell name), and which are ignored (`target`, `log`, and every
    top-level key but `[[service]]`), under `portable-declarations`;
  - that `${NAME}` in a probe target is substituted from the scope's launch environment at `up`, not from
    `[service.env]`, and is written into `config.json`, so a changed value restarts that process on the next `up`;
  - restart precedence: `[service.restart]` alone sets the policy, and `[service.startup]` maps to `on_failure` for the
    process's lifetime only without it, under `supervisor-compatibility`;
  - the probe failure threshold of one probe a second for the `--timeout` budget, so a changed `--timeout` restarts
    every probed process on the next `up`;
  - what `project update` does on a repeated `up`: an unchanged process keeps its pid, a changed one restarts, and an
    undeclared one is stopped and removed;
  - that a restart truncates the process's log file, no rotation is configured, and earlier output is not kept;
  - process-compose 1.122.0 or newer on `PATH`, which `winter doctor` checks and `service up` enforces; the 107-byte
    control socket limit and its fallback under `XDG_RUNTIME_DIR`, else the first writable of `TMPDIR`, `TEMP`, `TMP`,
    `/tmp`, `/var/tmp`, `/usr/tmp`, and the working directory; and stale recovery on Linux only, with the by-hand steps
    elsewhere, under `recovery-platforms`.
- The section replaces process-compose's own "does not yet hold" line of the topic, and says the provider is built in
  and active whenever its configuration file exists. The topic test that checks one line per backend now checks this
  section in place of process-compose's line; the other backends keep their one-line checks.
- `context/verification/matrix.md` of `winter-workspace` gains `workspace:manual-process-compose`, run in a scratch
  workspace under a temporary directory with process-compose 1.122.0 on `PATH`. Its setup puts a stand-in `winter`
  script first on the scratch `PATH` that prints fixed `export` lines for the scope, so the Launch line's
  `winter env <scope> --resolve` (supervisor-config.md, Launch line) never reaches an installed `winter`; the built
  binary is started by its path, as `context/tooling/development.md`, Running the built binary, says. Its steps and
  results:
  - `service up` of a scope with a probed `db` and a probed `api` depending on it starts both, `api` after `db` is
    healthy; `service status --json` shows both running and healthy.
  - A second `service up` keeps both pids and start times; changing `api`'s `cmd` and running `service up` again gives
    `api` a new pid and keeps `db`'s.
  - Removing a declared `worker` from `config.toml` and running `service up` leaves no `worker` process in
    `service status --json` or in the process table.
  - `service down <scope>/api` stops `api` alone and leaves the daemon and `db` running.
  - `service logs --follow` over two scopes prints lines of both; a `service restart` of a followed service truncates
    its log, and follow continues with the new lines and none of the old repeated; ending follow with SIGINT leaves the
    services running.
  - With the daemon killed by SIGKILL and its children left, `service down <scope>` reaps the recorded session and
    removes the socket file and `state.json`; with the daemon stopped by SIGSTOP, `service up` fails, once the
    supervisor's client gives up on the list call, naming the session and the socket, and signals nothing.
  - A scope root long enough to put `<state>/pc.sock` past 107 bytes places the socket under
    `$XDG_RUNTIME_DIR/winter-pc-<uid>/`.
- No production code changes.

## Acceptance

- The topic tests of `crates/core/src/topics.rs` pass: every `winter-workspace` code span of the topic parses to a
  command the build holds.
- A component test: `context setup/service-orchestration` prints the process-compose section, naming
  `.winter/config/service-process-compose/config.toml` and 1.122.0, and no "does not yet hold" line for process-compose.
- `workspace:manual-process-compose`, run once on Linux against process-compose 1.122.0, gives every stated result, and
  the run is recorded on the change.
- `cargo test -p winter-workspace-dev` passes the context-tree rules with the new method in the matrix.
- `cargo dev gate full` exits 0.
