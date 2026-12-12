---
name: worker-env
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/process/child_env.py::AllowlistedEnv
  - blizzard/src/blizzard/runner/config.py::RunnerConfig
  - blizzard/src/blizzard/runner/host_config.py::_own_tables
external: github:paul-gross/blizzard#2783
---

# Worker environment values

Lets a runner's config set the environment variables its workers see ([worker-env.md](../spec/worker-env.md)). Delivers
`product:worker-env-in-runner-config` and `engineering:worker-env-refusals`.

## Change

- `runner[].worker.env`, a `session` `OPEN_TABLE` of strings, and `runner[].worker.env_file`, a `session` absolute path,
  writable in the runner record like `worker.env_passthrough`. Each key is declared in `runner/config_keys.py`, parsed
  in `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, reaching each launch
  through `RunnerConfig.worker_env(tracing)` and `HarnessSettings.worker_env`, exported to `contracts/config/host.json`,
  and given its account in `docs/deployment/runner-settings.md`, a row in the knob list, and a change note
  (`engineering:knob-account`).
- `AllowlistedEnv.worker_overlay()` builds the worker-only layer, and `SessionEnvironment` carries it as `overlay`, read
  at `capture`, so the env file is read once per worker launch; `worker()` applies it and `tool()` does not, so git,
  checks, and probes do not see the values ([worker-env.md](../spec/worker-env.md)).
- The refused names are the union of the layers the runner writes, imported from the modules that write them; a refused
  name in `worker.env` is a refused write, and an unreadable env file or a refused name in it fails the launch naming
  the file and, for a refused name, the line.
- An `OTEL_*` name in `worker.env` or the env file is dropped with a warning at launch while runner tracing is on; a
  model-override name in `env_passthrough` is dropped with one startup warning, as an `OTEL_*` name is.
- blizzard-context states the worker-only layer and its refusals in `architecture/system-shape/worker-boundary.md` in
  the same change (`bzh:owed-claims-landed`).
- `docs/deployment/worker-spawn.md` shows test parallelism set this way.

## Acceptance

- A variable set in `worker.env`, and one in the env file, reach a launched worker but not a node check, and
  `worker.env` wins a name both state: `blizzard:unit-test-scoped`.
- `ANTHROPIC_MODEL` in `worker.env` is refused; in `env_passthrough` it reaches no worker and startup warns once:
  `blizzard:unit-test-scoped`.
- An unreadable env file fails the spawn naming the path; a file stating `PATH` fails it naming the path and line:
  `blizzard:unit-test-scoped`.
- `OPENCODE_CONFIG` and a telemetry name the runner writes are refused in `worker.env`: `blizzard:unit-test-scoped`.
- With tracing on, an `OTEL_*` name in `worker.env` reaches no worker and the launch warns: `blizzard:unit-test-scoped`.
- A worker launched after a write sees the new value, and a running one keeps its own: `blizzard:component-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
