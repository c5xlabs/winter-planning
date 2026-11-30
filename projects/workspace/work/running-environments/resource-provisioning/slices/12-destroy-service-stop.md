---
name: destroy-service-stop
external: github:paul-gross/winter#443
depends-on:
  - epic:running-environments/service-orchestration
  - epic:parallel-workspaces/environment-lifecycle
code:
  - winter-workspace/crates/core/src/env_destroy.rs::destroy
  - winter-workspace/crates/core/src/env_destroy.rs::run
  - winter-workspace/crates/core/src/commands/ws/destroy.rs::run
  - winter-workspace/crates/core/src/bootstrap.rs::Action
---

# Stopping an environment's services in `ws destroy`

Adds step 8 of [destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Per
target, and its Service stop section: one `services::dispatch` with the invocation's `&ProviderIndex`, `Verb::Down`, and
the bare pattern `<env>` of [provider-contract.md](../../service-orchestration/spec/provider-contract.md), Dispatch,
over the invocation's `DispatchPorts`, whose `providers` one `services::builtin()` call of `env_destroy::run` answered;
a warning per failed cell or `DispatchError`; the unrecorded env's warning; and, for each provider `services::active`
answers whose every call for `<env>` returned `Ok`, the removal of the paths of its `env_state`. Workspace-scope
services are never selected. Delivers `product:destroy-stops-services` but its `--no-provision-teardown` bullet, under
`decision:builtin-service-providers` and `decision:running-environments/scope-environment/incomplete-launch-refusal`,
each a registered deviation.

## Change

- `env_destroy::run` gains `host: &dyn ProviderHost` and `interrupts: &Interrupts` beside its `ports`, as destroy.md,
  Domain and System, give, and `commands/ws/destroy.rs` passes `cx.host` and `cx.interrupts`; `run` calls
  `services::builtin()` once and builds `DispatchPorts` from its `ports`, `host`, `interrupts`, and `env`, its loaded
  `Workspace`, and that list; `env_destroy::destroy` gains the `dispatch: &DispatchPorts<'_>` parameter of destroy.md,
  Domain, and every target of the invocation gets the same one; its existing callers and tests pass one.
- `env_destroy::run` also builds the `ProviderIndex` once per `ws destroy`, before the first target, with
  `services::active` and then `declared_index` with `ReadDeclared::WhenSeveral`, keeping an `Err` of `services::active`,
  `RemovedLayout`, as the index's `Err`; `env_destroy::destroy` gains the `index` parameter of destroy.md, Domain, and
  hands the `Ok` index to `dispatch(dispatch, diagnostics, &index, Verb::Down, [<env>])`; an `Err` index is the
  `DispatchError` warning, with no call and no state removed, for every target (destroy.md, Service stop, index).
- `env_destroy::destroy` runs the stop after step 6 and before step 9, so before any worktree is removed; `--dry-run`
  ends at step 5 and stops nothing.
- `NoProvider` and `NoCell` do nothing and fail nothing.
- `bootstrap.rs`'s `Action` gains `ServicesStopped`, `services_stopped`, location the provider, and
  `ServiceStateRemoved`, `service_state_removed`, location the path, each with its text.
- A `DispatchError` or a `Failed` or `Scope` cell is one warning on stderr, `stopping services — <provider>: <message>`,
  and never fails the target, with or without `--strict`; every cell is still called.
- An env selected by its directory alone gets one warning naming the env and saying its index and port base are unknown,
  which `dispatch` writes (provider-contract.md, Fan-out); `env_destroy` writes none of its own. That warning and the
  calls `dispatch` still makes for it, with `WINTER_ENV`, `WINTER_WORKSPACE_PORT_BASE`, and `WINTER_SERVICE_PREFIX`
  alone, are `epic:running-environments/service-orchestration`'s.
- State: each existing path of `env_state(root, <env>)` of a provider with no failed call is removed whole, then
  `<d>/.winter` when it is empty; a provider with a failed call, or with no cell, keeps its state; an `io::Error` is
  `RepoError` `removing service state — <cause>`, the target fails, and teardown goes on.
- `crates/core/topics/ws/destroy.md` says that the env's services in every active provider are stopped before its
  worktrees go, workspace-scope services keep running, and a failed stop is a warning.

## Acceptance

- Component tests through the re-exported `env_destroy::destroy`, handed a `DispatchPorts` whose `providers` hold the
  test's own `ServiceProvider` and the index `declared_index` builds over it, since `builtin()` is fixed and an
  `InProcess` run cannot reach a test provider: a destroy of `alpha` with `force` calls `down` for `alpha` before the
  first `worktree remove`, writes `services_stopped` naming the provider, removes the provider's state paths with
  `service_state_removed`, then `<root>/alpha/.winter`, and succeeds.
- A component test: no workspace-scope service is selected by the call.
- A component test: a provider whose `down` fails writes one warning naming it, keeps its state, and the target still
  succeeds; with two providers, the other's state is removed.
- A component test through `InProcess` with an `Err` index: a workspace holding the removed
  `.winter/config/winter-service-<backend>/` layout, which `services::active` refuses as `RemovedLayout` for every
  backend whether or not `builtin()` implements it, runs `ws destroy --force alpha beta`, which writes one
  `stopping services` warning per target, calls no `down`, removes no state, and both targets succeed.
- A component test: a `Collision` writes one warning naming both providers, removes no state, and the target succeeds.
- A component test through `InProcess`: a workspace with no active provider runs `ws destroy --force alpha` with no
  call, no warning, and success.
- A component test: an env with a directory and no registry record has exactly one warning saying its index and port
  base are unknown on stderr, the one `dispatch` writes, and none from `env_destroy`.
- A component test through `InProcess`: `ws destroy alpha --dry-run` stops nothing and writes no `services_stopped`; one
  through `destroy` with `dry_run` and the test provider records no call.
- A component test: a state path that cannot be removed fails the target with `removing service state — …`, and the
  worktrees are still removed.
- `cargo dev gate slice` exits 0.

## Out of scope

- `--no-provision-teardown` leaving the stop in place, and `--strict` leaving a failed stop a warning:
  `destroy-provision-phase`, which registers both options.
- Each backend's own `down` and `env_state`: the provider epics.
