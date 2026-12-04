---
name: worker-env
code:
  - blizzard/src/blizzard/runner/process/child_env.py::AllowlistedEnv
  - blizzard/src/blizzard/runner/config.py::RunnerConfig
  - blizzard/src/blizzard/runner/host_config.py::_own_tables
---

# Worker environment values

Lets a runner's config set the environment variables its workers see ([worker-env.md](../spec/worker-env.md)). Delivers
`product:worker-env-in-runner-config` and `engineering:worker-env-refusals`.

## Change

- `runner[].worker.env`, a `session` `OPEN_TABLE` of strings, and `runner[].worker.env_file`, a `session` absolute path,
  writable in the runner record like `worker.env_passthrough`. Each key is declared in `runner/config_keys.py`, parsed
  in `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, carried to `LoopConfig`
  by `LoopContextFactory.build`, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- `AllowlistedEnv` builds a worker's environment in the order the spec gives, reading the env file at each launch.
- A refused name in `worker.env` is a refused write; an unreadable env file or a refused name in it fails the launch
  naming the file and line.
- A model-override name in `env_passthrough` is dropped with one startup warning, as an `OTEL_*` name is.

## Acceptance

- A variable set in `worker.env`, and one in the env file, reach a launched worker, and `worker.env` wins a name both
  state: `blizzard:unit-test-scoped`.
- `ANTHROPIC_MODEL` in `worker.env` is refused; in `env_passthrough` it reaches no worker and startup warns once:
  `blizzard:unit-test-scoped`.
- A worker launched after a write sees the new value, and a running one keeps its own: `blizzard:component-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- `docs/deployment/worker-spawn.md` shows test parallelism set this way: `blizzard:docs-references`.
