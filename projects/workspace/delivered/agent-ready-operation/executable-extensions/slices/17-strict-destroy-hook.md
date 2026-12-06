---
name: strict-destroy-hook
external: github:paul-gross/winter#620
depends-on:
  - env-destroy-hook-phase
  - epic:running-environments/resource-provisioning
code:
  - winter-workspace/crates/core/src/env_destroy.rs::Target::tear_down
  - winter-workspace/context/verification/matrix.md
---

# `ws destroy --strict` stops on a failed hook

Adds the `--strict` path of step 9 of [lifecycle-hooks.md](../spec/lifecycle-hooks.md), Results, and of
[destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Per target: a failed
`on_env_destroy` hook ends the target with `StrictAbort(Hook)`, and the worktrees stay. The hook phase reads
`Options.strict`, which `epic:running-environments/resource-provisioning` registers along with `StrictAbort` and
`StrictPhase`, leaving `StrictPhase::Hook` to this epic. Delivers the strict half of the destruction bullet of
`product:lifecycle-contributions` and the acceptance of `engineering:hook-phase-accounting`. Strict teardown keeps the
effects of earlier steps in its report. `--strict` behaves as the reference does, under
`decision:parallel-workspaces/environment-lifecycle/teardown-policy`.

## Change

- `termination.rs`'s `StrictPhase` gains `Hook`, rendered `on_env_destroy hook`.
- In `Target::tear_down`, a failed dispatch under `Options.strict` emits `RepoError` `StrictAbort { env, phase: Hook }`
  after the hook's own `RepoError`, completes the target with success false, and stops. The worktrees, the directory,
  the self-exclude block, and the index stay. Without `--strict` the path of `env-destroy-hook-phase` holds unchanged.
- The `ws/destroy` topic says that with `--strict` a failing hook stops the teardown and keeps the environment.
- `context/verification/matrix.md`, `workspace:manual-ws-destroy`, gains the case `--force --strict` with a failing
  hook.

## Acceptance

- A component test: `ws destroy feat --force --strict` with a failing `on_env_destroy` emits the hook's `RepoError` and
  then `StrictAbort` naming `on_env_destroy hook`. `feat` completes with success false, and its worktrees, directory,
  exclude block, and registry entry are unchanged. The events of earlier steps, the provision teardown's included, stay
  in the run's output.
- A component test: `ws destroy alpha beta --force --strict`, where `alpha`'s hook fails, stops `alpha` with its
  worktrees kept and still tears down `beta`.
- A component test: with `--strict` and a hook that succeeds, the teardown completes as without it.
- A recorded scenario under `scenarios/ws-destroy/`: `ws destroy feat --force --strict` with a failing hook exits 1 and
  keeps the worktrees, matching the reference.
- `cargo dev gate full` exits 0.

## Out of scope

- Registering `--strict` and forwarding it to nested children: `epic:running-environments/resource-provisioning`.
