---
name: hook-verification-context
external: github:paul-gross/winter#619
depends-on:
  - workspace-hook-phase
  - env-init-hook-phase
  - env-destroy-hook-phase
code:
  - winter-workspace/context/verification/matrix.md
  - winter-workspace/context/architecture/changes.md
---

# Contributor context for hooks and declared scripts

Brings the contributor context of `winter-workspace` in line with the hooks once all three phases run. The manual
exercises of `ws init` and `ws destroy` gain hook cases. The interrupt exercise gains the one case no test can send: a
SIGINT while a hook runs, which ends the invocation as Execution policy, process tree, of
[invocation-contract.md](../spec/invocation-contract.md) gives, under `decision:agent-ready-operation/execution-policy`.
Where a change goes names `scripts.rs` as the one way a declared script is started. Each earlier slice added its own
module row and topic text; this one adds what none of them owns. No source under `crates/*/src` changes.

## Change

- `context/verification/matrix.md`, `workspace:manual-ws-init`: the exercise also applies to a change to `hooks.rs` or
  `scripts.rs`. It gains cases on a scratch extension whose three hooks each log their name, working directory, and
  `WINTER_*` variables. The cases are: bare `ws init` logs `on_workspace_reconcile` once, at the root. `ws init alpha`
  logs `on_env_init` in `alpha` with its index. `ws init --all` logs the workspace hook once and then each
  environment's. The flow "A failing hook among three" of [lifecycle-hooks.md](../spec/lifecycle-hooks.md), Flows,
  prints as given and exits 1. Under `adopt_extensions = "none"` nothing is logged.
- `workspace:manual-ws-destroy` gains two cases. `on_env_destroy` logs while the worktrees still exist. A failing hook
  without `--strict` exits 1 with the teardown completed.
- `workspace:manual-interrupt` gains a case: SIGINT sent to the terminal's foreground group while an `on_env_init` hook
  sleeps prints the aborted notice, and the binary exits 1 without waiting for the hook. The hook, which is in the same
  group, receives the SIGINT.
- `context/architecture/changes.md`, A domain module, gains a rule. A step that runs a program an extension or the
  workspace declares goes through the preflight and the call of `scripts.rs`, and its tests use scripts written into the
  isolated tree.
- Files touched: `context/verification/matrix.md`, `context/architecture/changes.md`.

## Acceptance

- The architecture test passes: every new link resolves, and every command line in the new cases is one the context
  rules allow.
- `workspace:manual-ws-init`, `workspace:manual-ws-destroy`, and `workspace:manual-interrupt`, run by hand with the new
  cases on a build of this slice's base, each end as their success conditions state.
- `cargo dev gate slice` exits 0.

## Out of scope

- The `--strict` case of `workspace:manual-ws-destroy`: `strict-destroy-hook`.
- Docs for `winter doctor` and `winter lint`: `epic:agent-ready-operation/workspace-diagnostics` and
  `epic:agent-ready-operation/context-quality`.
