---
name: env-destroy-hook-phase
external: github:paul-gross/winter#614
depends-on:
  - hook-dispatch
  - epic:parallel-workspaces/environment-lifecycle
code:
  - winter-workspace/crates/core/src/env_destroy.rs::run
  - winter-workspace/crates/core/src/env_destroy.rs::destroy
  - winter-workspace/crates/core/src/env_destroy.rs::Target::tear_down
---

# `ws destroy` runs the environment hook before its worktrees go

Adds step 9 of `ws destroy` in [lifecycle-hooks.md](../spec/lifecycle-hooks.md), System, which
[destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Per target, assigns to
this epic. Step 9 runs `dispatch(OnEnvDestroy, Scope::Env { name, index })` after the children are retired and before
the worktrees are removed. The index comes from `lookup(name)` over the registry the run already read, as Dispatch,
index, gives it. Builds the path without `--strict` of the Results row for step 9: the failure is remembered, teardown
goes on, and the target fails at the end. That is a registered deviation under
`decision:parallel-workspaces/environment-lifecycle/teardown-policy`, because the reference exits 0. Delivers the
non-strict half of the destruction bullet of `product:lifecycle-contributions`, and its last bullet: the hook is its own
step, apart from the provision and service steps 7 and 8 that `epic:running-environments/resource-provisioning` owns.
Also delivers `engineering:hook-phase-accounting` for teardown, under
`decision:agent-ready-operation/executable-extensions/hook-policy`.

## Change

- `destroy` gains `env_index: i64`. `run` computes it per selected name with `env_index::lookup` over the registry it
  read for its selection, since `destroy` reads no registry itself. `destroy`'s re-export from `lib.rs` keeps the new
  signature, and its tests pass an index.
- `Target::tear_down` calls `hooks::dispatch` after the children step and before `remove_worktrees`, with an `Emit`
  built over the target's `diagnostics` and `sink`, as lifecycle-hooks.md, Domain, gives the call. A failure is
  remembered: the worktrees, the directory, the self-exclude block, and the index are still handled, and the target
  completes with success false.
- `--dry-run`, a dirty refusal, an unreadable inventory, a child that keeps the environment, and a missing env directory
  each end the target before step 9, so no hook runs.
- The `ws/destroy` topic says that each adopted extension's `on_env_destroy` runs in `<root>/<env>` while its worktrees
  still exist. It says that a failing hook fails that environment and the teardown continues.

## Acceptance

- A component test: `ws destroy feat --force` runs `on_env_destroy` with cwd `<root>/feat`, `WINTER_ENV=feat`, and
  `WINTER_ENV_INDEX` equal to the index the registry records. The hook lists `<root>/feat` and finds every declared
  worktree present. After the run the worktrees and the directory are gone and the index is released.
- A component test: a name the registry does not record gets `WINTER_ENV_INDEX` equal to `lookup`'s suggestion: its
  alias position, or else its hash slot.
- A component test: a failing hook emits its `RepoError`. The worktrees are still removed, the directory removed, the
  exclude block stripped, and the index released. The target completes with success false, and the command exits 1.
- A component test: `ws destroy alpha beta --force`, where `alpha`'s hook fails, runs both hooks, each with its own
  index, and tears down both environments.
- Component tests: `--dry-run` runs no hook and lists none. A dirty refusal without `--force` runs no hook.
- `cargo dev gate slice` exits 0.

## Out of scope

- `--strict`: `strict-destroy-hook`.
- Provision teardown and the service stop: `epic:running-environments/resource-provisioning`.
- Recorded reference scenarios: `env-hook-scenarios`.
