---
name: guidance-and-manual-check
external: github:paul-gross/winter#466
depends-on:
  - tmux-provider
---

# Agent guidance and the real-tmux check for the tmux provider

Adds the tmux provider to the `setup/service-orchestration` topic, which
`epic:running-environments/service-orchestration` adds under the Setup topics of
`epic:agent-ready-operation/context-navigation`, so an agent configuring tmux services learns what the provider supports
before it starts one. Adds the manual method `workspace:manual-tmux` that the tests row of
[sessions-and-launch.md](../spec/sessions-and-launch.md), System, names: no test may start tmux, so the behaviour of a
real server is checked by hand once the provider is reachable. Delivers the disclosure of rotation, retention, shutdown
survival, and follow approximations in `product:tmux-observation` under
`decision:running-environments/provider-tmux/log-mode-support`, the explicit port and probe limits of the same
requirement, the attach and prerequisite bullet of `product:tmux-terminal-services`, and the explicit unsupported-system
behaviour of `product:tmux-owned-recovery` under `decision:running-environments/provider-tmux/recovery-identity`.

## Change

- `crates/core/topics/setup/service-orchestration.md` replaces its one line for tmux, which says this build does not yet
  hold the backend, with a tmux section stating, from [service-declarations.md](../spec/service-declarations.md),
  [sessions-and-launch.md](../spec/sessions-and-launch.md), [observation-and-logs.md](../spec/observation-and-logs.md),
  and [stop-and-recovery.md](../spec/stop-and-recovery.md):
  - the configuration directory `.winter/config/service-tmux/` with `config.toml` and its `config.local.toml` overlay,
    the top-level keys, the `[[service]]` keys with `command` deprecated for `cmd`, `session_prefix` deprecated for
    `service_prefix`, and `log = "memory"` refused;
  - the session `<prefix>-<scope>` on the `winter` server, that a session is the workspace's only by its marks, and the
    attach command `tmux -L winter attach -t '=<session>:'`;
  - the two log modes: `file` persists timestamped segments under `<scope root>/.winter/logs/`, kept across `restart`
    and `down`, rotated at `rotate_size_bytes` into `max_rotations` segments and pruned after `retention_seconds` at the
    next `up`, `0` disabling each; `pane` keeps the terminal and its visible lines alone, lost at `down`, with follow
    approximated by line counts;
  - that a reported port is the declaration's, neither bound nor probed by Winter; the probe types and their limits, the
    `log` pattern in Python's `re` dialect and uptime measuring the service process;
  - recovery on Linux only, with `pgrep` and `ps`, and on another system the commands that stop a pane's processes by
    hand; and the prerequisites the tmux checks of `winter doctor` test, tmux and `winter` on a login shell's `PATH`
    among them.
- `context/verification/matrix.md` of `winter-workspace` gains `workspace:manual-tmux`, run on Linux in a scratch
  workspace under a temporary directory with tmux on `PATH` and `TMUX_TMPDIR` set inside that workspace, ending with
  `tmux -L winter kill-server` under it. Its steps and expected results:
  - `service up workspace` of a file-mode and a pane-mode service creates `<prefix>-workspace` with both marks;
    `tmux -L winter attach -t '=<prefix>-workspace:'` shows both panes; `service status --json` reports both running.
  - The file-mode log holds timestamped lines; `service restart workspace/<file service>` rotates it into `.1` and
    capture continues; `service logs --follow` prints new lines of both services, and SIGINT ends it with both running.
  - `service down workspace/<file service>` stops that service and leaves its pane shell and the session;
    `service down workspace` removes the session.
  - A session of the expected name made by hand without marks makes `service up` and `service down` exit 1 and stays
    running.
- The topic test that holds one line per backend checks the tmux section in place of tmux's line; the other backends
  keep their one-line checks.
- No production code changes.

## Acceptance

- A topic test: no line of `setup/service-orchestration` says this build does not yet hold tmux.
- The topic tests of `crates/core/src/topics.rs` pass: every `winter-workspace` code span of the topic parses to a
  command the build holds.
- A component test: `context setup/service-orchestration` prints the tmux section, naming
  `.winter/config/service-tmux/config.toml` and the attach command.
- `workspace:manual-tmux`, run once on Linux against a real tmux, gives every stated result, and the run is recorded on
  the change.
- `cargo test -p winter-workspace-dev` passes the context-tree rules with the new method in the matrix.
- `cargo dev gate full` exits 0.

## Out of scope

- tmux and procps on each supported system: the provider coverage of `epic:rust-adoption/workspace-release` under
  `decision:supported-systems`.
