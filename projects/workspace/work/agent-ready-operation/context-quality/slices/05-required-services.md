---
name: required-services
external: github:paul-gross/winter#721
depends-on:
  - extractability
code:
  - winter-workspace/crates/core/src/services/commands.rs::catalog
---

# The `required-services` check validates service references against the built-in providers' catalog

Adds `required_services` to `lint/builtin.rs` and moves `catalog` from `services/commands.rs` to `services.rs`, as
[builtin-checks.md](../spec/builtin-checks.md), Domain, gives them, and builds its required-services section. Delivers
the `required-services` bullet of `product:quality-check-catalog`: each `required_services` entry of the workspace's
`.winter/config.toml` that is not `<scope>/<service>` or names no service of the active providers' catalog is reported,
with near-miss suggestions, and a warning stands for the check when entries exist and no provider is active. Under
`decision:agent-ready-operation/context-quality/builtin-checks`, `decision:builtin-service-providers`, and
`decision:workspace-provision-handlers`: only the text of the workspace's own `config.toml` and the built-in providers
are read. The Debug record per failed provider is that of [lint.md](../spec/lint.md), Domain. Builds on `CORE` and the
`builtin` module of `extractability`; the catalog merge is that of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Command entries.

## Change

- `services.rs` holds `catalog`, `pub(crate)` and unchanged: `workspace/<n>` per workspace-scoped name, sorted, then
  `*/<n>`, sorted; an `Err` entry gives nothing. `service_catalog` of `services/commands.rs` calls it there, and its
  output does not change. The `services.rs` row of `context/architecture/structure.md` gains `catalog`, and its
  `lint/builtin.rs` row gains `required_services` and the `services` and `services::dispatch` calls, toward lint.md's
  row.
- The stand-in of `crates/core/tests/support/stand_in_provider.rs` gains a mode whose `declared` fails, for the tests
  below, and `#![allow(dead_code, reason = "each test target uses part of the module")]`, as its siblings
  `stand_in_git.rs` and `in_process.rs` carry, since no one test target calls every item.
- `required_services` scans the lines of `.winter/config.toml` for `required_services =` as a text scan, joining a
  bracketed value across lines, and takes each double-quoted, then each single-quoted, string as a reference at the
  key's line. With no reference it reads no provider and answers nothing.
- With references it asks `services::active`; a non-empty answer gives the catalog through `declared_index` with
  `ReadDeclared::Always`, its warning and every provider line sent to a sink, and one Debug record per failed provider.
  Each reference that does not split into two non-empty parts fails as malformed; with a catalog, each that is not in it
  fails as unknown, with up to three suggestions of score 0.1 or more. With no provider, or a removed layout, it adds
  one `warn` with no line after the reference findings.
- `lib.rs` re-exports `required_services` by name for the component tests, as `lint-scopes` does.

## Acceptance

- Component tests (`workspace:component-test`) over a fixture with one active provider, the stand-in of
  `crates/core/tests/support/stand_in_provider.rs` declaring workspace-scoped `db` and env-scoped `api`, and
  `.winter/config.toml` line 1 `required_services = ["workspace/db", "alpha/api", "workspace/dbx", "nope", "alpha/ap"]`.
  It gives three `fail` findings, each source `core`, check `required-services`, file `.winter/config.toml`, line 1, in
  this order:
  - `.winter/config.toml: unknown workspace-scoped service 'workspace/dbx' in 'project'. No provider declares a service
    named 'dbx' with scope 'workspace'. Did you mean: workspace/db?`,
    with the remediation `Check the service name for typos. Available services: workspace/db, */api`;
  - `.winter/config.toml: required_services entry 'nope' in 'project' is not a valid scope-qualified name. Expected
    format: 'workspace/<service>' or '<env>/<service>'.`;
  - `.winter/config.toml: unknown env-scoped (scope='alpha') service 'alpha/ap' in 'project'. No provider declares a
    service named 'ap' with scope 'project'. Did you mean: */api?`.
- A component test: a value spread over three lines reports at the key's line; a `required_services` key under any table
  and a quoted string in a trailing comment are read as references; `required_services` entries in `config.local.toml`
  and in an extension's `winter-ext.toml` give no finding.
- A component test: with no provider active, `nope` still fails, and one `warn` follows with the message
  `required_services references cannot be validated: no service provider is active`, file `.winter/config.toml`, and no
  line. With no reference and a provider whose `declared` fails, the check answers nothing and, with the log switched to
  Debug, writes no record.
- A component test: a provider configuration at its removed layout gives one `warn` whose message starts
  `required_services references cannot be validated:` and names both paths.
- A component test: a provider whose `declared` fails leaves stderr empty at the default log threshold, and with the log
  switched to Debug writes `catalog: <backend> service provider — <failure>`.
- The `service catalog` component tests (`workspace:component-test`) pass unchanged.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Building `DispatchPorts` for the check from the run's host and loaded workspace: `lint-run`.
