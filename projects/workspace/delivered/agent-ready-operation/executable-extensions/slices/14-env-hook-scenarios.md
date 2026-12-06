---
name: env-hook-scenarios
external: github:paul-gross/winter#617
depends-on:
  - program-capture
  - env-init-hook-phase
  - env-destroy-hook-phase
---

# Recorded scenarios of the environment hooks

Records `ws init <env>` and `ws destroy` with extension hooks against the reference tool and replays them against the
binary. This proves the `on_env_init` and `on_env_destroy` rows of [lifecycle-hooks.md](../spec/lifecycle-hooks.md) and
the hook rows of [invocation-contract.md](../spec/invocation-contract.md), Seams, end to end, under
`decision:functional-parity`. Each hook script execs a `[[stub]]` program, as `engineering:program-call-capture` gives
for a script seam, so the record holds the working directory and contract variables each hook received. Delivers
`engineering:program-call-capture`'s record bullet for this epic's hooks, and puts its replay bullet, which
`program-capture` proves, in force over them. Each registered deviation carries its `[deviation]` decision and expected
result.

## Change

- Scenarios under `scenarios/ws-init/` and `scenarios/ws-destroy/` are recorded with `cargo dev record`. Each fixture
  workspace has one project cloned from a fixture remote and two standalone extensions, `a` and `b`. Each extension's
  directory, its `winter-ext.toml`, and its hook scripts come from the scenario's `files/`, which keeps a file's execute
  bit. A hook script that is to be observed execs the stub `hookcall`, whose `env` lists the base five,
  `WINTER_WORKSPACE_PORT_BASE`, and the scope trio.
- No fixture declares `nested`, a provision handler, or a service provider, and `ws init` is never run bare, so the
  reference runs no step another epic owns.
- No production code changes.

## Acceptance

- `ws-init` scenarios: `ws init feat` with `a` and `b` records two calls in order `a`, `b`. Each has cwd
  `<ROOT>/ws/feat`, `WINTER_ENV=feat`, the allocated `WINTER_ENV_INDEX`, and each extension's own `WINTER_EXT_DIR`,
  `WINTER_EXT_PREFIX`, and `WINTER_EXT_CONFIG_DIR`. The flow "A failing hook among three", where `b` exits 3 and a third
  extension declares no hook, exits 1. Under `adopt_extensions = "none"` no call is recorded. A hook declared `""`
  records no call for that extension.
- `ws-init` refusal scenarios: a hook declared `../escape.sh`, a missing script, and a script without its execute bit
  each fail that extension, record no call for it, and let the other extension's hook run.
- `ws-destroy` scenario: `ws destroy feat --force` records one call per extension, with cwd `<ROOT>/ws/feat` and the
  recorded index, and the tree after the step holds no worktree of `feat`.
- Deviation scenario, with `decision:parallel-workspaces/environment-lifecycle/teardown-policy` and `expected/`:
  `ws destroy feat --force` with a failing `on_env_destroy` exits 1 with the teardown completed, where the reference
  exits 0.
- Deviation scenario, with `decision:reference-crashes` and `expected/`: an `on_env_init` hook that prints the byte
  `0xff` shows the line with `U+FFFD`, and its exit code decides its result. The reference ends with a
  `UnicodeDecodeError`.
- `cargo dev gate full` exits 0.

## Out of scope

- Bare `ws init` and `ws init --all`, whose reference run also writes the files of other epics' extension steps:
  `workspace-hook-scenarios`.
- `--strict`: `strict-destroy-hook`.
