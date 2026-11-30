---
name: tmux-client
external: github:paul-gross/winter#451
depends-on:
  - declaration-load
---

# The tmux calls, the server environment, and session ownership

Adds to `services/tmux/client.rs` the `TmuxClient` and the Tmux calls of
[sessions-and-launch.md](../spec/sessions-and-launch.md), with the System rows for the server and the tmux executable,
the Server environment, Session name, `SessionRow`, and `Ownership`. Delivers the exact-target bullet of
`product:tmux-owned-recovery` and the shared-server half of the namespace bullet of `product:tmux-terminal-services`,
under `engineering:tmux-environment-boundary`. The no-server reading, the exact targets, and the kill check are
registered deviations under `decision:running-environments/provider-tmux/reference-corrections`; the markers are one
under `decision:running-environments/provider-tmux/recovery-identity`.

## Change

- `services/tmux.rs` gains the constants `SOCKET`, `MARK_WORKSPACE`, `MARK_SCOPE`, `WIDTH`, and `HEIGHT`, which this
  slice's calls are the first to read.
- `services/tmux/client.rs` holds `SessionName`, `session_name`, `SessionRow`, `Ownership`, `Pane`, and `TmuxClient`;
  each is `pub` and re-exported by name from `lib.rs` as sessions-and-launch.md, Visibility, gives, permanently, as
  `TmuxSessionName`, `tmux_session_name`, `TmuxSessionRow`, `TmuxOwnership`, `TmuxPane`, and `TmuxClient`.
- The client finds the first `tmux` on the snapshot's `PATH` with `find_program`, once per action, and runs it by that
  absolute path as `Program::Argv`; none found is a failure "tmux not found on PATH" naming tmux as a prerequisite to
  install.
- The calls `sessions`, `create`, `windows`, `panes`, `send`, `capture`, `hook client value`, and `kill`, as the table
  gives them: every call is `<tmux> -L winter …`, stdin null, output captured, no timeout; every target is `=<name>:` or
  `=<name>:<window>.<pane>`, never a bare `=<name>`. `create` writes both markers in the same tmux command, the
  workspace mark being the canonicalized root.
- `sessions` reads the three no-server stderr forms as no rows; any other non-zero exit is a failure naming the socket
  and tmux's stderr. `kill` lists the sessions again after exit 1 and fails when the name is still listed.
- Every tmux call runs with the Server environment: `remove` holds every name of the environment `OsPrograms` gives a
  child that is not in the list, and `env` the listed names the snapshot sets, every `LC_*` name, and the fixed `PATH`.
- `session_name`: `session_prefix` when declared, else `Invocation.service_prefix`; both empty is a failure naming the
  two sources; the name is `<prefix>-<scope>`, the workspace scope being the literal `workspace`.
- `Ownership` of a name from one `sessions` call, as the table gives it, comparing names byte for byte.
- `context/architecture/structure.md`'s `services/tmux` row names the client and the program port it calls.

## Acceptance

- Unit tests over a recording `RunPrograms`: each call's argv starts with the absolute tmux path and `-L winter`; each
  target is colon-terminated and exact; an env named `v1.2` is addressed `=winter-v1.2:`.
- A unit test: `create` is one call holding `new-session -d -s <name> -c <scope root> -x 200 -y 50` and the two
  `set-option` commands with the canonical root and the scope.
- Unit tests of `sessions`: each of the three no-server stderr forms gives no rows; exit 1 with other stderr fails
  naming the socket and the stderr.
- Unit tests of `kill`: exit 0 is done; exit 1 with the name listed again fails; exit 1 without it is done.
- Unit tests: `panes` splits each line at its first space and skips a line whose pid does not parse; the hook client
  value of a socket path holding a comma parses from the last two commas and drops the `$` of the session id; two fields
  fail.
- A unit test of the Server environment: with `WINTER_ENV` and `VIRTUAL_ENV` in the snapshot and `GIT_SSH_COMMAND` not,
  the call removes all three, sets `HOME`, `LC_CTYPE`, and the fixed `PATH`, and sets no `WINTER_*` name.
- Unit tests of `Ownership`: a row `winter-alpha` is `Absent` for `winter-a`; an empty workspace mark is `Unmarked`;
  another root, or this root with another scope, is `Foreign`; this root and scope are `Owned`.
- Unit tests: `session_prefix` wins over `service_prefix`; neither is a failure naming both; no tmux on `PATH` fails
  before any call.
- `cargo dev gate slice` exits 0.

## Out of scope

- Doctor's reads (`-V`, `show-environment -g`, the default server): `doctor-checks`.
- What each action does with each `Ownership`: `up`, `down`, `restart`, and `status`.
