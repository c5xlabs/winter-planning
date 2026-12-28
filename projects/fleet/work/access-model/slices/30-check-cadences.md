---
name: check-cadences
external: github:c5xlabs/winter-fleet#3119
depends-on:
  - check-claims
code:
  - blizzard/src/winter_fleet/hub/domain/cadence/sweep.py::TenantCadence
  - blizzard/src/winter_fleet/hub/domain/cadence/mint.py::CadenceMint
---

# The start check, at a cadence

Stops a cadence from minting once its person has left. It builds the cadence row of [work.md](../spec/work.md) §Starting
a step for `product:checked-at-start`.

## Change

- The sweep judges a due cadence's person, and again in the transaction that mints.
- Moments missed this way owe one run, as any missed schedule does.

## Acceptance

- Built to enforce, a departed person's cadence mints nothing, and mints one run for all it missed once the person is
  back. Built to log, it mints and writes the event. Verify with `blizzard:component-test-scoped`.
- A person removed between the sweep and the mint gets no mint. Verify with `blizzard:component-test-scoped`.
