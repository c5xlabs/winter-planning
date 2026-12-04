---
name: host-loop-timeouts
code:
  - blizzard/src/blizzard/runner/loop_wiring.py::open_runner_stepper
  - blizzard/src/blizzard/runner/loop_wiring.py::RunnerStepper
  - blizzard/src/blizzard/runner/lifecycle/shutdown_drain.py::ShutdownDrain
  - blizzard/src/blizzard/runner/lifecycle/model.py::pause_park_drain_expired
  - blizzard/src/blizzard/runner/host_settings_reader.py::HostSettingsReader
---

# Host loop timeouts

Makes the runner loop's hub-call timeout and the shutdown wait for workers host settings
([inventory.md](../spec/inventory.md) §Host). Delivers part of `product:constants-promoted`,
`engineering:one-read-path`, and removes the shutdown pair named by `engineering:sweep-pairs`.

## Change

- `hub_timeout_seconds` (`NUMBER`, default `30.0`) and `shutdown_drain_seconds` (`INTEGER`, default `60`), `pass` keys.
  Each key is declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by
  `HostSettingsReader._resolve`'s copy-forward so a record write reaches it, exported to `contracts/config/host.json`,
  and given its account in `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- `open_runner_stepper` passes `RunnerStepper` a `timeout` from `HostSettingsReader.live`; the stepper already rebuilds
  its client when the value moves.
- `ShutdownDrain` reads `shutdown_drain_seconds` when shutdown starts, and `pause_park_drain_expired` reads the same key
  from `ctx.config`.

## Acceptance

- With the timeout moved, the next pass's hub client uses it: `blizzard:unit-test-scoped`.
- Shutdown waits the configured time before killing workers, and a parked survivor expires at the same value:
  `blizzard:unit-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
