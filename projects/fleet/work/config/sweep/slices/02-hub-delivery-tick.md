---
name: hub-delivery-tick
code:
  - blizzard/src/blizzard/hub/delivery/flow_driver.py::FlowDriver
  - blizzard/src/blizzard/hub/composition.py::build_services
---

# Hub delivery tick

Makes the delivery driver's idle tick a setting ([inventory.md](../spec/inventory.md) §Hub). Delivers part of
`product:constants-promoted` and `engineering:one-read-path`.

## Change

- `delivery_tick_seconds`, a `pass` `NUMBER`, default `2.0`. Each key is declared in `hub/config_keys.py`, parsed in
  `hub/config.py`, exported to `contracts/config/hub.json`, given a web settings catalog entry, and given its account in
  `docs/deployment/hub-settings.md` (`engineering:knob-account`), with a change note.
- `FlowDriver` takes `tick: Callable[[], float]` built from `HubConfigSource`, the shape `ActionPassDriver`'s bound
  already takes, and reads it at each wait.
- `WAKE_FLOOR_SECONDS` stays in code.

## Acceptance

- With the key moved, the driver's idle wait follows it from the next wait without a restart:
  `blizzard:unit-test-scoped` under the controlled clock.
- The key is in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers the key: `web:unit-test-scoped`.
