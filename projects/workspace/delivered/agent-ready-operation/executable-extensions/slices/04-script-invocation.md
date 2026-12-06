---
name: script-invocation
external: github:paul-gross/winter#607
depends-on:
  - epic:parallel-workspaces/component-runtime
  - epic:parallel-workspaces/workspace-configuration
---

# Build the call of a declared script

Adds the call of each script row to `crates/core/src/scripts.rs`: the argument vector, working directory, standard
input, process group, deadline, and environment that [invocation-contract.md](../spec/invocation-contract.md) gives the
two hook rows, the two doctor probe rows, and the two lint check rows of Seams. The environment is built from Domain's
variable groups and its tracing row. Builds Domain, the script rows of Seams, Shell use, and the timeout, output,
interaction, inheritance, and process-group lines of Execution policy. Delivers `engineering:external-participation` for
the call: only an argument vector and variables cross to the child. Also delivers the inheritance acceptance of
`engineering:invocation-authority` and the signals bullet of `product:controlled-execution`, under
`decision:agent-ready-operation/execution-policy` and
`decision:agent-ready-operation/executable-extensions/protocol-integration`. Nothing starts a call yet.

## Change

- `scripts.rs` builds one `Call` per row from values its caller passes: the workspace root, and for an extension row the
  extension's source, resolved prefix, and `config_dir`. It also takes the configuration's `service_prefix` and port
  layout, the env name and index of an env hook, and for a lint row the scope word, the paths, and the binary's path.
  The extension-declarations set supplies these values to the callers. This module does not read it.
- Every row runs `Program::Argv` with the resolved script path as the one argument, `Stdin::Inherit`, `Group::Inherit`,
  and no timeout. The hook rows add a working directory of `<root>/<env>` or the root, and the probe and lint rows use
  the root.
- Variables per row, as Seams lists them: the base five, the workspace port `port_base(0)`, and for an env hook the
  scope trio, with `WINTER_PORT_BASE` computed without overflow as Domain gives it. A workspace probe gets
  `WINTER_WORKSPACE_DIR` alone. The lint rows add `WINTER_CLI`, `WINTER_LINT_SCOPE` (`all`, `repo`, `env`, `changed`),
  and `WINTER_LINT_PATHS` joined with newlines. Paths are absolute. `WINTER_EXT_CONFIG_DIR` is named and never created.
- No row sets the scope trio for the workspace scope or sets `GIT_TERMINAL_PROMPT`, and no row removes a variable except
  `TRACESTATE` as the Tracing row gives. Everything else comes from the program port's composition of the snapshot:
  `WINTER_LAUNCH_TIME` dropped and `GIT_SSH_COMMAND` defaulted.
- Tracing follows Domain's Tracing row through `CommandTracer::child_context`. When it answers a context, `TRACEPARENT`
  is overwritten and `TRACESTATE` is set from it or removed. When it answers none, the inherited values pass through.
- `lib.rs` declares `scripts` and `context/architecture/structure.md` gains its row, if `script-preflight` has not
  landed first. Otherwise the row gains the call.
- A lint row takes its scope as the `WINTER_LINT_SCOPE` word and the list of paths. `LintScope` of the spec's Check
  results is `lint-runners`'.

## Acceptance

- Unit tests per row: argv, cwd, stdin, group, timeout, and the exact set of variables added or removed match the row of
  Seams. The env hook for `feat` at index 3, with `base_port = 5000` and `ports_per_env = 7`, has `WINTER_ENV=feat`,
  `WINTER_ENV_INDEX=3`, `WINTER_PORT_BASE=5021`, and `WINTER_WORKSPACE_PORT_BASE=5000`. The workspace hook adds no
  `WINTER_ENV`, `WINTER_ENV_INDEX`, or `WINTER_PORT_BASE`. The workspace probe adds `WINTER_WORKSPACE_DIR` alone.
- A unit test: the calls of the workspace hook, both probes, and both lint checks neither set nor remove `WINTER_ENV`,
  `WINTER_ENV_INDEX`, or `WINTER_PORT_BASE`, so the program port's copy of the snapshot reaches the child with them
  unchanged; the env hook's call sets all three. The values a child observes are proved through the command by
  `workspace-hook-phase`.
- A unit test: an index whose port base exceeds `i64` writes the exact decimal sum.
- A unit test: a `config_dir` that does not exist becomes `WINTER_EXT_CONFIG_DIR` as given, and nothing is created.
- A unit test: no row's call sets or removes `GIT_TERMINAL_PROMPT`, `WINTER_LAUNCH_TIME`, or `GIT_SSH_COMMAND`, which
  the program port's composition of the snapshot decides.
- Unit tests of tracing: with a context of a traceparent alone, `TRACEPARENT` is replaced and an inherited `TRACESTATE`
  removed. With none, both inherited values pass through.
- A unit test: `WINTER_LINT_PATHS` for two paths is the two absolute paths joined by one `\n`, and `WINTER_LINT_SCOPE`
  is each of the four words.
- `cargo dev gate slice` exits 0.

## Out of scope

- Starting a call and reading it back: `hook-dispatch` streams it, `probe-runners` and `lint-runners` capture it.
- The setup command, env band, and nested rows: `epic:parallel-workspaces/workspace-bootstrap`,
  `epic:running-environments/scope-environment`, and `epic:parallel-workspaces/nested-workspaces`.
- The dashboard's closed stdin and `GIT_TERMINAL_PROMPT=0`: the epic that starts an init run in-process, under
  `initiative:workspace-dashboard`.
