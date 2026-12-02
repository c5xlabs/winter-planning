---
name: env-init-hook-phase
external: github:paul-gross/winter#613
depends-on:
  - hook-dispatch
  - epic:parallel-workspaces/environment-lifecycle
code:
  - winter-workspace/crates/core/src/env_create.rs::steps
  - winter-workspace/crates/core/src/env_create.rs::allocate
---

# `ws init <env>` runs the environment hook after its worktrees

Adds step g of `reconcile_env` in [lifecycle-hooks.md](../spec/lifecycle-hooks.md), System, which
[init.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/init.md), reconcile_env, assigns to this
epic: `dispatch(OnEnvInit, Scope::Env { name, index })` with the index step a allocated. The hook runs whatever steps d
and f reported, and its failure fails the target as the Results row for step g gives. Delivers the environment-init
bullet of `product:lifecycle-contributions`. Delivers `engineering:hook-phase-accounting` for initialization: a hook's
result is reported beside the structural results, and no hook is skipped for an earlier failure. Also covers the
continuation half of the second bullet of `product:controlled-execution` across the environments of `--all`, under
`decision:agent-ready-operation/executable-extensions/hook-policy`.

## Change

- `allocate` answers the index it recorded as well as whether it succeeded. `steps` keeps that index and, after the
  worktree fan-out, calls `hooks::dispatch` with `Scope::Env { name, index }` and the `Emit` it already holds, as
  lifecycle-hooks.md, Domain, gives the call. An `Ok(false)` makes the target's success false, and a sink ending stops
  the run.
- A failed allocation (step a) or env directory (step b) still ends the target before any later step, so no hook runs. A
  missing source checkout (d) or a failed worktree (f) does not prevent the hook.
- `ws init --all` runs each environment's hook inside that environment's target. A failed hook fails only that
  environment, and the next environment is still attempted.
- The `ws/init` topic says that `ws init <env>` and each environment of `--all` run each adopted extension's
  `on_env_init` after the worktrees, in `<root>/<env>`, and that a failing hook fails that environment.

## Acceptance

- A component test of the flow "A failing hook among three" in lifecycle-hooks.md, Flows: extensions `a`, `b`, and `c`,
  where `b`'s `on_env_init` exits 3 and `c` declares none. `ws init feat` emits the worktree events, then `a`'s hook
  events and `hook_ran`, then `b`'s hook events and its `RepoError`. `feat` completes with success false, and the run
  exits 1.
- A component test: the hook observes cwd `<root>/feat`, `WINTER_ENV=feat`, `WINTER_ENV_INDEX` equal to the index the
  registry records for `feat`, and `WINTER_PORT_BASE` equal to `port_base` of that index. Each declared project's
  worktree exists when the hook runs.
- A component test: with one project's source checkout missing, the hook still runs. The target reports both the
  `SourceCheckoutMissing` error and the hook's success, and completes with success false.
- A component test: when the env directory cannot be created, the hook does not run.
- A component test: `ws init --all` over `alpha` and `beta`, where `alpha`'s hook fails, runs both hooks, each with its
  own index. `beta` completes with success true and the run exits 1.
- A component test: running `ws init feat` twice runs the hook twice, and the second run emits `hook_ran` again.
- `cargo dev gate slice` exits 0.

## Out of scope

- The workspace hook of `--all`: `workspace-hook-phase`.
- Recorded reference scenarios: `env-hook-scenarios`.
