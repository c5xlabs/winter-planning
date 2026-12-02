---
name: dispatch
external: github:paul-gross/winter#418
depends-on:
  - activation
  - epic:running-environments/scope-environment
---

# The `up` and `down` dispatch over one provider

Adds `Verb`, `dispatch`, `dispatch_with`, `ScopeEnvs`, `PerDispatch`, `Dispatched`, `CellOutcome`, and `CellResult` of
[provider-contract.md](../spec/provider-contract.md), Dispatch: Activation through `active`, then Selection, the cells
and filters of Fan-out, the calls per cell of `up` and `down`, one `Target` per call, the scope environment computed
once per scope and handed to every call as its `LaunchEnvironment`, the per-verb order and failure rules, and the
interrupt. With one active provider it owns every service, so every selected scope gives it a cell; two or more
providers are `ownership`'s. Delivers the selection bullets of `product:precise-service-selection`, the fan-out,
scope-environment, and launch-environment bullets of `product:service-control-outcomes`, and the dispatch half of
`engineering:service-selection-authority` and `engineering:service-observation-boundary`. It calls `compute` and
`launch_environment` of `epic:running-environments/scope-environment`'s consumers.md, with `Consumer::Launch` for `up`
and `Consumer::Observe` for `down`.

## Change

- `services/dispatch.rs` gains the types and both entries, each taking the caller's `&ProviderIndex`, built once per
  command by `declared_index` after `active`. `dispatch` is `dispatch_with` over a fresh `PerDispatch` built from the
  registry `state_registry` reads.
- `lib.rs`'s `services::dispatch` line gains `Verb`, `dispatch`, `dispatch_with`, `ScopeEnvs`, `PerDispatch`,
  `Dispatched`, `CellOutcome`, and `CellResult`, permanent; `dispatch_with` and `ScopeEnvs` have their first non-test
  reader in `epic:running-environments/resource-provisioning`.
- Selection: a scope is `workspace` or an env scope, a name the registry records or an environment `environments.rs`
  answers present, each once; a literal scope segment also selects its own name when `<root>/<name>` is a directory, so
  an env that exists only as a directory gets a cell and destroy.md's `dispatch(Down, [env])` is not `NoCell`. A
  pattern's scope segment selects a scope when it matches the name as `pattern_match::fnmatchcase`, one segment at a
  time, never across `/`, and `workspace` is selected only by the literal `workspace`. Env cells are sorted by name and
  the workspace cell is last.
- Filters: the distinct service segments of the patterns whose scope segment matches the cell's scope, in the order
  first given; a bare pattern matching the scope clears them. No filter makes one call with `<scope>`; each filter makes
  one call with `<scope>/<service>`, in filter order, so `down alpha/db alpha/api` is two calls and never `down alpha`.
- `PerDispatch::get` computes a scope on its first call for a consumer and answers the kept result after. An `Err` of
  `compute(Launch)` makes the scope's first call `CellResult::Scope` and no call of that scope is made; `Degraded` of
  `compute(Observe)` makes the call with the managed variables, and compute's warning is written. `Err(UnknownScope)` of
  `compute(Observe)` for an env scope still makes the scope's calls, each `LaunchEnvironment` removing the managed names
  and setting `WINTER_ENV=<env>`, `WINTER_WORKSPACE_PORT_BASE`, and `WINTER_SERVICE_PREFIX` alone, and `dispatch` writes
  one warning naming the env and saying its index and port base are unknown; the cells are not failed for it.
- Each call gets an `Invocation` over the ports and a reborrow of the command's `Diagnostics`, and `Verb::Up`'s budget.
- `up`: one call at a time in cell order; the first `Failed` or `Scope` ends the fan-out and every later call is
  `NotMade`. `down`: every call is made whatever the earlier ones returned.
- No cell selected is `NoCell`, with no call made; an index with no entry is `NoProvider`.
- An interrupt pending after a call returns makes every later call `NotMade` and `Ran.interrupted` true;
  `EnvError::Interrupted` from `compute(Launch)` does the same.
- `dispatch` writes only compute's warnings; nothing reaches stdout.

## Acceptance

- Unit tests over one test implementation and a workspace with envs `alpha` and `beta`: `up alpha` makes one call
  `alpha`; `up 'a*'` one call `alpha`; `up '*'` calls `alpha` and `beta` and not `workspace`; `up workspace '*'` calls
  `alpha`, `beta`, then `workspace`; `down alpha/db alpha/api` makes `alpha/db` then `alpha/api`; `down alpha/db alpha`
  makes one call `alpha`; `up ghost` is `NoCell` and records no call.
- Unit tests of the environment: two filters of one scope and a workspace pattern share one `compute` per scope, as a
  recording program port shows; each call's `LaunchEnvironment` holds that scope's `WINTER_ENV`, and a snapshot holding
  `WINTER_ENV=beta` never reaches an `alpha` call.
- Unit tests of failure: an `up` whose first call fails answers `Failed` then `NotMade` for every later call, and the
  provider records one call; a `down` whose first call fails still makes every call; a scope whose `compute(Launch)`
  fails is `Scope` and the scope's calls are not recorded; `Degraded` under `down` makes the call with the managed
  variables.
- A unit test: with the interrupt noted during the first `up` call, the later calls are `NotMade`, `interrupted` is
  true, and no later call is recorded.
- Unit tests of an unrecorded env: with `<root>/gamma` a directory the registry does not record, `down gamma` makes the
  call, its `LaunchEnvironment` holds `WINTER_ENV=gamma`, `WINTER_WORKSPACE_PORT_BASE`, and `WINTER_SERVICE_PREFIX` and
  no `WINTER_ENV_INDEX` or `WINTER_PORT_BASE`, one warning names `gamma`, and the cell is `Ok`; `up gamma` is `Scope`
  with `UnknownScope`; `down ghost` with no such directory is `NoCell`.
- A unit test: with a `ScopeEnvs` that already holds a scope's result, `dispatch_with` computes nothing for it.
- A unit test: an empty index is `NoProvider` and no call is recorded.
- `cargo dev gate slice` exits 0.

## Out of scope

- Two or more active providers: `ownership`.
- The diagnostics and exit of a failed or unmade call: `service-down-command` and `service-up-command`.
