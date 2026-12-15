---
name: hub-delivery-tick
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/delivery/flow_driver.py::FlowDriver
  - blizzard/src/blizzard/hub/composition.py::build_flow_driver
external: github:paul-gross/blizzard#2761
---

# Hub delivery tick

Makes the delivery driver's idle tick a setting ([inventory.md](../spec/inventory.md) §Hub). Delivers part of
`product:constants-promoted` and `engineering:one-read-path`.

## Change

- `delivery_tick_seconds`, a `pass` `NUMBER`, default `2.0`. Each key is declared in `hub/config_keys.py`, parsed in
  `hub/config.py`, exported to `contracts/config/hub.json`, and given a web settings catalog entry, its account in
  `docs/deployment/hub-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- `build_flow_driver` passes `FlowDriver` a `tick: Callable[[], float]` built from `HubConfigSource`, the shape
  `ActionPassDriver`'s bound already takes, and the driver reads it at each wait.
- `WAKE_FLOOR_SECONDS` stays in code.

## Acceptance

- With the key moved, the driver's idle wait follows it from the next wait without a restart:
  `blizzard:unit-test-scoped` under the controlled clock.
- No code reference to `TICK_SECONDS` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers exactly the hub's live keys: `web:unit-test-scoped` on `hub-settings-catalog.model.spec.ts`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
