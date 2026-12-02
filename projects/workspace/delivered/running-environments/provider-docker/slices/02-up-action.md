---
name: up-action
external: github:paul-gross/winter#469
depends-on:
  - docker-configuration
---

# `up` of a docker scope, and the compose identity of a scope

Builds `up` of [lifecycle.md](../spec/lifecycle.md), Up, without its readiness gate, on the seams it is the first to
call: `ScopeKind`, `DockerConfig::services` and `compose_file`, and the `project_prefix` field of
[configuration.md](../spec/configuration.md), Domain; `ComposeScope`, `compose_scope`, and `Precondition` of
[compose-calls.md](../spec/compose-calls.md), Domain, with its Project names, Scope preconditions, and Compose
environment; `Selection` of lifecycle.md, Domain; the start row of compose-calls.md, Calls, streamed to stderr; and its
Call results. `compose_scope` is the one derivation of a scope's project and file every later action calls. Delivers the
namespace, scope-purity, and empty-scope bullets of `product:docker-compose-scopes`, the substitution bullets of
`product:docker-port-values` under `decision:running-environments/provider-docker/port-assignment`, the partial-startup,
reconcile, and no-rollback bullets of `product:docker-targeted-lifecycle`, the signal rule of
`product:service-control-outcomes`, and the single interpretation and failure-versus-stopped parts of
`engineering:docker-native-control`. A Whole start of the file's undeclared services is the exception
`decision:running-environments/provider-docker/service-declaration-support` keeps.

## Change

- `DockerConfig` gains `project_prefix`: `false`, `0`, `0.0`, `""`, `[]`, and `{}` read as absent, a string as written,
  any other value as the TOML library displays it; `ScopeKind`, `services(kind)`, and `compose_file(kind)` are added.
- `compose_scope` answers `kind` `Workspace` exactly when the scope is `workspace`, and `project` `<prefix>-<scope>`,
  the prefix `project_prefix` when set, else `service_prefix`, passed as written; or the first precondition that holds:
  `Empty`, `NoPrefix`, `NoComposeFile`, then `ComposeFileMissing` when `host.is_file(F)` is false, naming `F`.
- The compose environment: `remove` the launch environment's `remove`; `env` its `env`, then
  `COMPOSE_PROJECT_NAME=<project>`, then `WSD_PORT_<NAME> = WINTER_PORT_BASE + i` per declared service of the scope's
  kind, a later entry replacing an earlier one of the same name; no substitution when the base is not a decimal integer,
  so the workspace scope, which has no `WINTER_PORT_BASE`, gets none.
- `Selection` is `Whole` exactly when the service segment is absent or exactly `*`; otherwise `Partial` of the declared
  services it matches as a glob, in declaration order.
- `up(call, target, env, budget)`: after the load, no declared service is `Ok` with one note, before the prefix and the
  file are checked; `NoPrefix`, `NoComposeFile`, or `ComposeFileMissing` is exit 1 naming which; `Partial([])` is `Ok`
  with one note naming the target; then `compose -p P -f F up -d [S…]` with `Group::Shared` and `call.interrupts`, each
  output line written to `call.diagnostics` and none to stdout. A `Partial` start writes one note naming `S…` and the
  project.
- Every docker call is `Program::Argv` with `docker` looked up on the child's `PATH` as `find_program` does, `cwd` the
  workspace root, each with the Env, stdin, group, and output of its row of compose-calls.md, Calls. The start row: Env
  `compose`, stdin inherited, `Group::Shared` with `call.interrupts`, `stream` → stderr.
- Call results: a call that cannot be started is exit 1, `docker cannot be started: <cause>`; `Exit::Code(c)` is `c`;
  `Exit::Signal(n)` is `256 - n`; an interrupt pending when a call returns ends the action with exit 1, `interrupted`.
  Nothing is rolled back.

## Acceptance

- Unit tests of `project_prefix`: `false`, `0`, `""`, and `[]` are `None`; `7` is `"7"`.
- Unit tests of `compose_scope`: `project_prefix` `app` gives `app-alpha`; none gives `winter-workspace` for
  `workspace`; each precondition is shown answering while the later ones would also hold, `Empty` with an empty prefix
  included; `ComposeFileMissing` names the cleaned path.
- Unit tests of the environment: feature services `api` and `db` with `WINTER_PORT_BASE=4020` give `WSD_PORT_API=4020`
  and `WSD_PORT_DB=4021`; reordering them swaps the values; a caller's `WSD_PORT_API` is replaced; `WINTER_PORT_BASE=x`
  and the workspace scope give no substitution.
- Unit tests over a recording program port: `alpha` and `alpha/*` record `compose -p winter-alpha -f <F> up -d` with
  `cwd` the workspace root, stdin inherited, and `Group::Shared` with the call's interrupts; `alpha/a*` over declared
  `api` and `db` records `up -d api`; `alpha/zz` records no call and is `Ok`; `compose up` exiting 17 is 17, and ending
  by signal 15 is 241; an unstartable `docker` is exit 1 naming the cause.
- A unit test: an interrupt noted while the fake `compose up` runs answers `interrupted`.
- A unit test: a scope with a compose file and no declared service records no call and answers `Ok` with its note,
  unlike `down` (lifecycle.md, Up and Down).
- `cargo dev gate slice` exits 0.
