---
name: workspace-hook-phase
external: github:paul-gross/winter#612
depends-on:
  - hook-dispatch
  - epic:parallel-workspaces/workspace-bootstrap
  - epic:agent-ready-operation/extension-declarations
code:
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
---

# `ws init` runs the workspace hook once

Adds step 3a of [lifecycle-hooks.md](../spec/lifecycle-hooks.md), System, to `bootstrap::reconcile`. The step runs
`dispatch(OnWorkspaceReconcile, Scope::Workspace)` after the standalone target and before `agents_md::refresh`, in bare
`ws init` and in the workspace part of `ws init --all`. Its failure ends the run as the Results row for step 3a gives.
Delivers the workspace-hook bullet of `product:lifecycle-contributions` and the workspace-scope signals of
`product:controlled-execution`. Also delivers the ambient-variable acceptance of `engineering:invocation-authority`
through the command, and the stdin and interaction lines of Execution policy in
[invocation-contract.md](../spec/invocation-contract.md), under `decision:agent-ready-operation/execution-policy`.

## Change

- `reconcile_loaded` calls `hooks::dispatch` once the standalone target has completed, or once its finalize has run when
  no standalone target ran. It does so before the safety refresh of `AGENTS.md`. The call takes an `Emit` built over the
  invocation's `diagnostics` and `sink`, which `reconcile_loaded` takes since
  `epic:agent-ready-operation/extension-declarations`
  ([extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md),
  Domain). A sink ending stops the run as every other step's does, and a run that ended `Stopped` earlier never reaches
  the step.
- `Ok(false)` makes the run's success false, so `ws init` exits 1 under reconciliation.md's exit rule. No target is
  completed for the hook, and the safety refresh still runs.
- `ws init --all` runs the step in its workspace part, before `discover`, once per invocation. `ws init <env>` never
  reaches it.
- The `ws/init` topic no longer says that no form runs extension hooks. It says that bare `ws init` and `--all` run each
  adopted extension's `on_workspace_reconcile` once, after the standalone repositories, with the workspace root as
  working directory.

## Acceptance

- A component test: bare `ws init` with two extensions whose `on_workspace_reconcile` each log their call runs each hook
  once, after the standalone target's `TargetCompleted` and before the `agents_md_updated` action. The working directory
  is the root.
- A component test: `ws init --all` over two environments runs the workspace hook once, before the first environment's
  `TargetStarted`. `ws init feat` runs it zero times.
- A component test: a failing workspace hook gives the run a `RepoError` naming the extension, and the run completes
  with success false. No `TargetCompleted` is emitted for the hook, and the safety block of `AGENTS.md` is still
  refreshed.
- A component test: with `WINTER_ENV=other`, `WINTER_ENV_INDEX=9`, and `WINTER_PORT_BASE=1` in the invocation's
  snapshot, the hook observes those three values unchanged, with `WINTER_WORKSPACE_DIR` and `WINTER_WORKSPACE_PORT_BASE`
  set as the row gives.
- An executable test: the built binary's bare `ws init`, with `answer` piped to its stdin, runs a hook that reads one
  line from stdin and logs it, and the log holds `answer`. With `GIT_TERMINAL_PROMPT` unset in the invocation, the hook
  sees none.
- `cargo dev gate slice` exits 0.

## Out of scope

- The environment hooks: `env-init-hook-phase` and `env-destroy-hook-phase`.
- Recorded reference scenarios of bare `ws init` with a hook: `workspace-hook-scenarios`.
- The interrupt during a running hook: `hook-verification-context`.
