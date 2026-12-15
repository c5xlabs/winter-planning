---
name: host-loop-timeouts
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/loop_wiring.py::open_runner_stepper
  - blizzard/src/blizzard/runner/loop_wiring.py::RunnerStepper
  - blizzard/src/blizzard/runner/loop_wiring.py::with_loop_context
  - blizzard/src/blizzard/runner/lifecycle/shutdown_drain.py::ShutdownDrain
  - blizzard/src/blizzard/runner/lifecycle/model.py::pause_park_drain_expired
  - blizzard/src/blizzard/runner/host_settings_reader.py::HostSettingsReader
external: github:paul-gross/blizzard#2774
---

# Host loop timeouts

Makes the runner loop's hub-call timeout and the shutdown wait for workers host settings
([inventory.md](../spec/inventory.md) §Host). Delivers part of `product:constants-promoted` and
`engineering:one-read-path`, and removes the shutdown pair named by `engineering:sweep-pairs`.

## Change

- `hub_timeout_seconds` (default `30.0`) and `shutdown_drain_seconds` (default `60.0`), `pass` `NUMBER` keys. Each key
  is declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by `HostSettingsReader._resolve`'s
  copy-forward so a record write reaches it, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- `open_runner_stepper` and `with_loop_context` pass the hub client a timeout from `HostSettingsReader.live`;
  `RunnerStepper` already rebuilds its client when the value moves.
- `ShutdownDrain` reads `shutdown_drain_seconds` when shutdown starts, and the caller of `pause_park_drain_expired`
  passes the same value in place of the constant.

## Acceptance

- With the timeout moved, the next pass's hub client uses it: `blizzard:unit-test-scoped`.
- Shutdown waits the configured time before killing workers, and a parked survivor expires at the same value:
  `blizzard:unit-test-scoped`.
- No code reference to `_HTTP_TIMEOUT`, `SHUTDOWN_DRAIN_DEADLINE` remains, and comments and tests naming it are updated:
  `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
