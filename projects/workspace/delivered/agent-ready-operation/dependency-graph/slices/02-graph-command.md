---
name: graph-command
external: github:paul-gross/winter#704
depends-on:
  - graph-module
---

# `winter graph` prints the module graph as a listing or as JSON

Adds `crates/core/src/commands/graph.rs` and the `graph` topic. Builds [spec.md](../spec.md), Interfaces, whole: one
call to `graph::inspect`, the listing, the `--json` object, and the exits; the command row, `--json`, and the results
and exits are the delivered
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md),
[output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), and
[results and exit codes](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
Delivers the listing, empty, exit, and configuration-error bullets of `product:declared-module-dependencies`,
`product:dependency-query-consumption`, `product:dependency-evidence-completeness`, and the equality acceptance of
`engineering:shared-graph`. Under `decision:parallel-workspaces/component-runtime/json-encoding`,
`decision:parallel-workspaces/component-runtime/unswitched-log-records`, and
`decision:parallel-workspaces/component-runtime/unwritable-stdout`.

## Change

- `commands/graph.rs` registers `graph [--json]` and makes one call to `graph::inspect`. A `ConfigError` ends as
  `Termination::Config`, exit 1, with nothing on stdout. With no node it writes
  `no modules with a winter-ext.toml found` through `output::line`; otherwise one `<name> → <requires joined by ", ">`
  line per node, or `<name> → —`, through `output::text`. With `--json` it writes, through `output::document`, a
  `serde_json::Value::Object` built from `adjacency()`, each value an array of strings. Every run that loaded the
  configuration exits 0.
- `crates/core/topics/graph.md` covers what spec.md, Interfaces, lists for the topic, and `root.md` references it.
- `crates/core/tests/root.rs` `REGISTERED` gains `graph` in its sorted place, its length one more, as its comment asks
  of a newly visible command.

## Acceptance

- A component test over the fixture of `graph-module`: the listing is `a → —` then `b → a, zz`; `--json` is the one line
  `{"a":[],"b":["a","zz"]}`; two runs give byte-identical stdout.
- A component test: the object `--json` prints equals the map `build_graph(...).adjacency()` answers over the same
  workspace.
- A component test: a workspace with no module prints `no modules with a winter-ext.toml found`, and `{}` under
  `--json`; each exits 0.
- An executable test (`workspace:executable-test`): a module whose manifest has `hooks = 1` is absent from stdout under
  both forms, stderr holds the WARNING line naming it without `-v`, and the exit is 0; a configuration that does not
  parse exits 1 with nothing on stdout.
- The topic coverage and command-span unit tests of `crates/core/src/topics.rs` (`workspace:unit-test`) and the
  exact-list root help test of `crates/core/tests/root.rs` (`workspace:component-test`) pass with `graph` among the
  visible commands.
- `reading_commands_run_no_contribution` of `crates/cli/tests/read_without_execution.rs` (`workspace:executable-test`)
  passes with `["graph"]` and `["graph", "--json"]` added to its reading commands.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Recorded parity scenarios: `graph-scenarios`.
