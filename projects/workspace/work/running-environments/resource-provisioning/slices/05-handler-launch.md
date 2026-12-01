---
name: handler-launch
external: github:paul-gross/winter#436
depends-on:
  - provision-events
  - epic:running-environments/scope-environment
---

# Running one handler leg in its working directories

Adds the run of one action leg of one handler, [provision-declarations.md](../spec/provision-declarations.md), Launch,
handed its scope's computed environment: one `sh -c` per command in order, the working directories of its scope, the
environment, one span per working directory, the merged output read back line by line, and the leg's `HandlerOutcome`.
The environment is the Launch environment of
[consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md), Launch environment, from
`launch_environment` of `epic:running-environments/scope-environment`, with the `WINTER_WORKSPACE_DIR`, `WINTER_EXT_*`,
and trace-context names laid over it, under `decision:running-environments/resource-provisioning/handler-environment`, a
registered deviation. Delivers the command-sequence and per-worktree bullets of `product:preparation-partial-results`
and the working-directory bullet of `product:ordered-preparation`, at the shell seam `engineering:process-execution`
names.

## Change

- `provision/execute.rs` gains the leg run over a `Handler`, an `Action`, the scope, and a `Computed`: per working
  directory `ExecutionStarted`, one `ExecutionOutputLine` per line through the program port's `stream`, then
  `ExecutionCompleted` with the exit; a non-zero exit ends that directory's commands and the next directory still runs.
- Working directories follow Launch, cwd: `<root>` for workspace scope; `<root>/<env>`, or `<root>/<env>/<project>` with
  `project`, for feature-environment; `<root>/<env>/<repo>` per declared project repository, in declaration order, for
  feature-worktree.
- Each command is `Program::Shell` with `-c`, stdin inherited, no timeout, the snapshot's base environment without
  `WINTER_LAUNCH_TIME`, `MANAGED_NAMES` removed, the scope's variables laid over, and then the names Launch,
  environment, lays last, so they win over a band key of the same name.
- One operation span `provision handler <action>` per working directory, with `winter.handler`, `winter.env` on the two
  feature scopes, `winter.repo` for a project's directory, and `winter.exit_code`, failed on a non-zero exit or a
  command that cannot start; the child's `TRACEPARENT` and `TRACESTATE` are that span's.
- A command that cannot start, a missing working directory included, is one `ExecutionError` naming the handler's label
  with `provision command — <cause>`; the leg's later directories are not attempted and `HandlerOutcome.error` holds it.
- Nothing calls the leg run until `phase-execution`, so it, `run_leg`, is `pub` and re-exported by name from `lib.rs`
  for its tests, as destroy.md's Visibility paragraph gives for its entries; the types its signature names are
  re-exported already.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests with a recording program port: a two-command `apply` starts `sh -c <command>` twice, in order, in each
  working directory; a first command exiting 2 ends that directory's run, the second directory still runs, and the
  outcome holds both runs with `ok` false.
- Unit tests of working directories: each scope's directories are the spec's, a feature-worktree handler runs once per
  declared project repository in declaration order, and `project = "api"` runs only in `<root>/<env>/api`.
- Unit tests of the environment, read from the recorded call: a caller's stale `WINTER_PORT_BASE` never reaches a
  workspace-scope command; a feature-scope command gets `WINTER_ENV`, `WINTER_ENV_INDEX`, `WINTER_PORT_BASE`, and a key
  of the `<env>` band; `WINTER_WORKSPACE_DIR`, `WINTER_EXT_DIR`, `WINTER_EXT_PREFIX=project`, and
  `WINTER_EXT_CONFIG_DIR` hold the spec's values, and a band key named `WINTER_EXT_PREFIX` is overridden; no
  `WINTER_LAUNCH_TIME` is passed.
- A test in a `TempTree` with the operating system's programs: a variable exported and a directory changed by the first
  command are absent in the second, and a line written to stderr arrives as one `ExecutionOutputLine` with its
  terminator stripped.
- A unit test: a working directory that does not exist gives one `ExecutionError` with the label, no later directory is
  attempted, and `HandlerOutcome.error` is set.
- A component test through the re-exported `run_leg`, with the recording `CommandTracer` of
  `crates/core/tests/support/spans.rs`: one `provision handler apply` span per working directory with the four
  attributes, failed for the directory whose command exited non-zero, and the child's `TRACEPARENT` names it.
- `cargo dev gate slice` exits 0.

## Out of scope

- Computing the scope's environment once per scope and the `project` directory precondition: `phase-execution`.
- Deferring an interrupt around the running command: `run-interrupts`.
