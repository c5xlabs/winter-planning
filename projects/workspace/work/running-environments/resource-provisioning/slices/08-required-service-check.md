---
name: required-service-check
external: github:paul-gross/winter#439
depends-on:
  - run-interrupts
  - epic:running-environments/service-orchestration
---

# Checking a stage's required services

Adds `services::check` of [service-check.md](../spec/service-check.md) and the stage check of
[execution.md](../spec/execution.md), Phases: for a stage whose `required` is not empty under `CheckMode::Run`, the
providers `services::active` answers over `DispatchPorts.providers`, the catalog, the observation, the start of only the
services not running, and the wait under `ReadyRule::RunningAndHealth` for 120.0 s, every provider call through
`services::active`, `declared_index`, `collect_status`, `dispatch_with`, and `await_ready` of
[provider-contract.md](../../service-orchestration/spec/provider-contract.md), which
`epic:running-environments/service-orchestration` lands. `Scopes` implements its `ScopeEnvs`, so a started service and
its handlers share one `compute(Launch)` of their scope. Adds the `ServiceCheck` event of [events.md](../spec/events.md)
and the change events.md, Data, makes to
[output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md): `service_check`
after `no_handlers` in the `provision` and `clean` vocabulary. Delivers `product:required-service-preconditions` and
`engineering:provision-service-seam`, under
`decision:running-environments/resource-provisioning/service-precondition-policy` and
`decision:running-environments/resource-provisioning/required-service-validation`, each a registered deviation.

## Change

- `provision/services.rs` holds `check`, `CheckOutcome`, `Started`, and `CheckFailure`, following service-check.md,
  Check, steps 1 to 6: `NoProvider` when `services::active` answers an empty list, `Dispatch` when it answers `Err`; a
  `Dispatch(Collision)` when the index's `collision()` names a service two providers declare, with nothing observed or
  started, as Ownership refuses it; `Unknown` naming every token no `Some(Ok)` entry of one `declared_index` call holds,
  a provider whose `declared` failed counting as declaring nothing, with nothing started and no `declared` read again;
  one `<scope>/<service>` pattern per token not running, never the whole scope and no Implicit workspace start; `Start`,
  `Scope`, `NotReady`, `Dispatch`, and `Interrupted` as the spec maps each answer.
- Every started service is left running, whatever the outcome; the check stops nothing and records nothing.
- `check` takes the run's `dispatch: &DispatchPorts<'_>` and its `Scopes`, as service-check.md, Domain, gives, builds
  one `ProviderIndex` with `declared_index` and `ReadDeclared::Always` per check, after `services::active`, and hands
  that `&ProviderIndex` to its `collect_status`, `dispatch_with`, and `await_ready` calls (service-check.md, Check, step
  2).
- `execute::run`'s `interrupts` argument becomes `dispatch: &DispatchPorts<'_>`, the invocation's, from which it reads
  the `Interrupts` and which it hands to `check` (execution.md, Domain); it calls no provider itself.
- `Scopes` implements `ScopeEnvs`: `get` with `Consumer::Launch` answers the entry `launch` keeps, computing it on the
  first call for the scope from the inputs `DispatchPorts` gives `compute`, so whichever asks first, handler or start,
  the other reads the same entry; with `Consumer::Observe` it computes `compute(Observe)` on the first call for the
  scope, runs no lookup, and keeps that result apart from the Launch entry, as `ScopeEnvs` requires; no caller reaches
  it, since `dispatch_with` is called with `Verb::Up` alone.
- `check` is first called by `execute::run` here, but `execute::run` itself has no caller until `provision-commands`, so
  `check`, as `check_required_services`, since lib.rs already exports a `check`, and `CheckOutcome`, `Started`, and
  `CheckFailure` are `pub` and re-exported by name from `lib.rs` for their tests, as destroy.md's Visibility paragraph
  gives for its entries.
- `execute::run` checks each such stage before its first handler: a failed check fails the stage as a handler failure
  would; a `Scope` failure of the phase's own scope is `Precondition::Scope`; `Interrupted` is the interrupt of
  `run-interrupts`. Under `Bypass` it writes `ServiceCheck` with no outcome.
- `ProvisionEvent` gains `ServiceCheck`, rendered with `status`, `required`, `satisfied`, `started` with provider and
  target, and `failure` with kind, message, and services, and the text of events.md, Service check.
- Each `handler_result` of a checked stage carries the Summary of service-check.md: null, `skipped`, `ok`, or
  `started:<tokens>`.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests with a test `ServiceProvider` handed in `DispatchPorts.providers`: a token already running and healthy is
  `satisfied`, nothing is started, and the Summary is `ok`; a stopped token is started alone by one `up` call for
  `alpha/db`, never `alpha`, is waited for, and the Summary is `started:alpha/db`.
- Unit tests: a service with no probe passes once it runs; one still not running at 120.0 s on a test clock is
  `NotReady` naming it under `not_running`.
- Unit tests of failures, each failing the stage before its first handler and naming the services: no active provider is
  `no_provider`; an undeclared token is `unknown` with no `up` call; two test providers declaring `db` for `alpha` fail
  the stage with the `Collision` and no `status` or `up` call; a provider whose `declared` fails declares nothing, so
  its token is `unknown`; a failed `up` cell is `start` naming the provider, target, and unmade cells, and the services
  started before it stay listed as started and left running.
- A unit test: a stage under apply whose check fails ends its phase `aborted` at that stage; under clean the next stage
  still runs.
- A unit test: `--no-service-check` writes `service_check` with status `skipped`, makes no provider call, and each
  `handler_result` carries `skipped`.
- A unit test: a dependency stage, and a stage whose acting steps require nothing, make no provider call and write no
  `service_check`.
- A unit test with a recording lookup: a started service and the handler that requires it see one computation of
  `alpha`.
- A unit test over an `Interrupts` the test builds itself, with the test provider calling `note()` during the start: no
  wait poll runs and the run closes as `run-interrupts` gives.
- `cargo dev gate slice` exits 0.

## Out of scope

- Each backend's own start and status: `epic:running-environments/provider-tmux`,
  `epic:running-environments/provider-docker`, and `epic:running-environments/provider-process-compose`.
