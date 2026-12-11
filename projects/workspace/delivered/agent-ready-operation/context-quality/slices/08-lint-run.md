---
name: lint-run
external: github:paul-gross/winter#724
depends-on:
  - lint-scopes
  - extractability
  - file-size
  - required-services
  - ignore-rules
  - epic:agent-ready-operation/dependency-graph
  - epic:agent-ready-operation/executable-extensions
---

# `lint::run` checks each resolved scope and reports its events and counts

Adds `run`, `Summary`, `LintEvent`, `LintSink`, and `LintEnd` to `lint.rs`, as [lint.md](../spec/lint.md), Domain, gives
them, and builds lint.md, Run, with its counts. Delivers the each-scope-in-turn bullet of
`product:quality-content-scope`, the empty-changed-set bullet of `product:quality-changed-content`, the always-run
bullet of `product:quality-check-catalog`, `product:quality-contributed-checks`, the after-the-checks bullet of
`product:quality-scoped-exemptions`, and the counted half of the suppressed-findings bullet of
`product:quality-exemption-accountability`. Delivers `engineering:quality-read-authority` for the run and the in-process
graph of `engineering:quality-builtin-checks`. Under
`decision:agent-ready-operation/context-quality/contributor-accounting`,
`decision:agent-ready-operation/context-quality/check-source-precedence`,
`decision:agent-ready-operation/context-quality/builtin-checks`, and `decision:agent-ready-operation/execution-policy`.
The graph is `graph::build` and `Graph::adjacency` of `epic:agent-ready-operation/dependency-graph`; the lint programs
start through `checks::run_workspace_lint` and `checks::run_extension_lint` of
`epic:agent-ready-operation/executable-extensions`. Nothing calls `run` until `lint-command`.

## Change

- `run` calls `report_env`, then the `bare_name` shape check of each name before the load, then `config_load::load`,
  then `resolve`, answering `LintEnd::NoMatch` with the names as given; every scope is resolved before the first runs.
- Once per run it resolves the extension set, builds the graph and binds its adjacency map, takes `cli` from
  `host.executable()`, builds `DispatchPorts` from the host, interrupts, environment snapshot, loaded workspace, and one
  `services::builtin()` list, and makes one `Exemptions`.
- Per scope, in resolution order: a `--changed` scope with no path sends `Started` then a `Finished` of zeros and runs
  nothing. Otherwise it sends `Started`, runs `extractability`, `file-size`, and `required-services` as three outcomes
  of source `core`, then the workspace's lint outcome when declared, then each extension's, applies the exemptions to
  the findings in outcome order, and sends each kept finding, each diagnostic, each `Ignored` pair, and `Finished`.
- `Summary` counts as lint.md, Run, gives it: `contributors` is the number of outcomes; `total` is kept plus
  diagnostics; `fails` and `warns` by status; `ignored` by suppressed findings.
- A sink `Err` ends the run as `LintEnd::Stopped` with nothing more run. Otherwise it answers `Completed { failed }`,
  failed when some scope has a failing finding. It takes no lock, writes no file, and defers no interrupt.
- `context/standards/testing.md`, Tiers, lets a component test of `lint::run`, before and after the `lint` command
  reaches it, and of the `lint` command write lint scripts with `TempTree::executable` in its own tree and run them
  through the library, as it does for a command that dispatches hooks.
- The `lint.rs` row of `context/architecture/structure.md` gains `run`, `Summary`, `LintEvent`, `LintSink`, and
  `LintEnd`, the `builtin` and `ignore` children, and their calls, toward lint.md's row.
- `run` carries `#[allow(clippy::too_many_arguments, reason = "the one call of a command: …")]`, as `merge.rs` and
  `env_destroy.rs` do for their entries, since it takes eight parameters.
- `lib.rs` re-exports `run` as `run_lint`, `Summary`, `LintEvent`, `LintSink`, and `LintEnd` by name for the component
  tests, as `lint-scopes` does.

## Acceptance

- Component tests (`workspace:component-test`) calling `run` with a sink that collects events, over a fixture with
  environment `alpha` holding worktrees of `api` and `web`, a workspace lint script that prints one `warn` finding, and
  an adopted standalone with a manifest prefix and a lint script that prints one `fail` finding, and no content the
  `core` checks report:
  - the scope `alpha` sends `Started` labelled `env: alpha`, the `project` finding, the extension finding under its
    prefix, then `Finished` with `contributors` 5, `fails` 1, `warns` 1, and `ignored` 0, and answers
    `Completed { failed: true }`;
  - the names `api web` send the events of `repo: api` then those of `repo: web`;
  - with the extension's script printing a `warn` finding instead, the run answers `Completed { failed: false }`.
- A component test: each lint script receives `WINTER_CLI` equal to the test host's executable and `WINTER_LINT_PATHS`
  holding the scope's paths; with a workspace rule `paths = "**"` covering the scope added, every script still runs,
  receives the same `WINTER_LINT_PATHS`, and `contributors` is unchanged.
- A component test: under `adopt_extensions = "none"`, `contributors` is 4 and the extension's script does not run; an
  extension manifest that does not load adds one outcome holding a `fail` with check `manifest`, and the other
  contributors' findings are still sent.
- A component test: a `--changed` run with no changed file sends `Started` and a `Finished` of zeros, and a lint script
  that writes a marker file leaves none.
- A component test: a `[lint.ignore]` rule matching the extension's finding sends one `Ignored` after the findings, the
  `Finished` has `ignored` 1, and that finding counts in neither `total` nor `fails`; a `pass` finding counts in `total`
  alone.
- A component test: an extension's Markdown file referencing an installed module it does not declare gives the
  `does not declare it in requires` finding, and one referencing an uninstalled module gives the `unknown / uninstalled`
  finding, with no `winter` on the pinned `PATH`.
- A component test: names `api ghost` answer `LintError::Scope` with `Unknown` and the sink receives nothing; the name
  `a/b` answers `LintError::Selection` in a workspace whose configuration does not parse; a configuration that does not
  parse answers `LintError::Config`; `zz*` answers `NoMatch` with `["zz*"]`.
- A component test: a sink that answers `Err` on the first `Started` ends the run as `Stopped` with that ending, and a
  lint script that writes a marker file leaves none.
- A component test: across the runs above with no script that writes, no file of the fixture changes.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The command, its `--json` events, its human report, and its exit: `lint-command`.
