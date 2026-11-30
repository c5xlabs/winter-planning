---
name: launch-environment
external: github:paul-gross/winter#455
depends-on:
  - declaration-violations
  - process-table
code:
  - winter-workspace/crates/core/src/process.rs::Invocation
  - winter-workspace/crates/core/src/process.rs::run_with
  - winter-workspace/crates/core/src/process.rs::run_in_memory
  - winter-workspace/crates/cli/src/main.rs::main
  - winter-workspace/crates/cli/src/trace.rs::tests
  - winter-workspace/crates/core/tests/support/in_process.rs::InProcess
---

# The base, scope, and runtime environments, launch preflight, and the launch line

Adds the Base environment and scope sources, Launch preflight, and Launch line of
[sessions-and-launch.md](../spec/sessions-and-launch.md): the environments `B`, `S`, and `R`, the scope-source and
env-file source scripts, the preflight checks every launch or restart makes before its first mutation, and the text sent
to a pane. Delivers the precedence and preflight bullets of `product:tmux-launch-behavior` and the inherited-environment
half of the namespace bullet of `product:tmux-terminal-services`, under `engineering:tmux-environment-boundary`,
`decision:running-environments/scope-environment/inherited-environment`, and
`decision:running-environments/scope-environment/lookup-execution-policy`. The `cwd` and env-file refusals are
registered deviations under `decision:running-environments/provider-tmux/reference-corrections`; an unmapped workspace
service's pane without sources is kept under `decision:visible-gap-policy`.

## Change

- `B` is `process-table`'s; this slice reads it.
- `ProviderHost` gains `executable(&self) -> &Path`, and `process::Invocation` gains `executable`, as
  sessions-and-launch.md, Domain, gives them: `main.rs` fills it from `std::env::current_exe`, `run_with` hands it to
  the OS host, and every implementor gains the method, the in-memory host answering the path its test sets; `InProcess`
  and `run_in_memory` pass the binary they name. `launch.rs` reads it and never calls `current_exe` itself.
- `S` per action: `up` takes the `env` of its `LaunchEnvironment`; `down` and `status` the Observe one; `restart` runs
  the scope source with `--resolve` once per scope, only when a selected service has an `[env]` mapping; `logs` none.
- `R` of one service is `S` laid over `B`, then, when `env_file` is declared, the env-file source run at the service's
  launch directory with `R` so far.
- Both source scripts run `/bin/sh -c` as the row gives them, the first of `/bin/env` and `/usr/bin/env` shell-quoted,
  cwd the launch directory, stdin null, output captured; a non-zero exit fails "could not <what> (exit N): <stderr>";
  stdout splits at NUL, and an item without `=` or not UTF-8 fails. An env file that `call.host.is_file` does not find
  fails before the shell starts.
- Launch preflight, steps 1 to 5 per selected service in launch order: `CwdAbsolute` or `CwdOutside`; `EnvKey`,
  `EnvNul`, or the first `EnvReference`; a missing env file the line would source; every unresolved
  `env.<KEY> -> ${NAME}`; then the line. A failure ends the action before any mutation; unselected services and other
  scopes are not read.
- The launch line, in its order: `cd`, the scope sources when the Launch line's sources rule gives them, the env file
  (`set -a … set +a` when the mapping is non-empty), each `export` in order, the banner, then the command piped through
  `<exe> service tmux-log-writer` with `OTEL_SDK_DISABLED=true` when captured, or the bare command, or nothing for an
  interactive one. `<exe>` is `call.host.executable()`; values keep each reference as `"${NAME}"` and quote the rest
  with env-command.md's `quote`; `cmd` is never quoted.
- Everything above is in `services/tmux/launch.rs`, `pub`, and re-exported by name from `lib.rs` as
  sessions-and-launch.md, Visibility, gives, permanently, prefixed where a name would collide.

## Acceptance

- A unit test: the writer pipe of the line names the in-memory host's `executable()`, never the test executable.
- A unit test in `process.rs`: `run_with` over a test `Entry` whose `run` reads `cx.host.executable()`, built as the
  `ENTRIES` tables of `parse.rs` are, answers the invocation's `executable`.
- Unit tests over a recording `RunPrograms`: the scope source's argv ends `winter-service-tmux-env alpha --resolve`; its
  NUL-split output becomes `S`; an item without `=` fails; exit 3 fails with the exit and the trimmed stderr; an absent
  env file fails naming it, with no program started.
- Unit tests of preflight: `cwd = "../x"` fails naming the service; an `[env]` key `A-B` fails naming service and key;
  an unresolved reference fails naming every `env.<KEY> -> ${NAME}`; an unselected service with a bad mapping fails
  nothing; no failure is preceded by a recorded mutating call.
- Unit tests of the line: a captured feature service's line holds, in order, the `cd`, the
  `winter env 'alpha' --resolve` source, the env file under `set -a`, the exports, the banner, and the writer pipe
  naming `<scope root>/.winter/logs/<name>.log`, `--rotate-size`, and `--max-rotations`; an interactive service's line
  ends at the banner; a pane-mode service ends with `&& <cmd>`; an unmapped workspace service's line sources neither the
  scope nor the env file.
- `cargo dev gate slice` exits 0.

## Out of scope

- Sending the line: `up` and `restart`. Using `R` for probes: `status`.
