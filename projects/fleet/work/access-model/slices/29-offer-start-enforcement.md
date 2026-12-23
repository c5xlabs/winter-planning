---
name: offer-start-enforcement
depends-on:
  - check-next-step
  - check-hub-steps
  - check-cadences
  - awaiting-person
  - member-handover
  - adopt-operator-work
code:
  - blizzard/src/winter_fleet/hub/config_keys.py::HUB_REGISTRY
---

# The setting that stops unattributed work

Lets an operator turn the start check from logging to stopping. It delivers `engineering:start-check-warns-first` by the
`[access]` setting of [work.md](../spec/work.md) §Starting a step. It waits for every start to be checked, for handover
to exist, and for the operator's work to have found a person, since the operator is no member once sign-in is on
(`decision:access-model/landing`).

## Change

- `[access] start_check` takes `log`, the default, or `enforce`, and is read at each pass.
- The hub settings page says what each does, how to find what would stop, and how to hand it over. A change note names
  the key and says the default will become `enforce`.

## Acceptance

- The key parses, refuses another value, and changes the next claim, next step, hub step, and mint alike. Verify with
  `blizzard:component-test-scoped`.
- A hub that ran with sign-in off and set to enforce starts all its work after sign-in is turned on. Verify with
  `blizzard:component-test-scoped`.
- The configuration contract is current and additive. Verify with `blizzard:config-contract` and `blizzard:compat`.
- The page's references resolve and the change note passes. Verify with `blizzard:docs-references` and
  `blizzard:change-notes`.
