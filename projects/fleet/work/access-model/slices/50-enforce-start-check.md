---
name: enforce-start-check
depends-on:
  - prove-departed-person
  - document-work-person
code:
  - blizzard/src/winter_fleet/hub/config_keys.py::HUB_REGISTRY
---

# Stop unattributed work by default

Moves the default of `[access] start_check` to `enforce`, in the minor release after the one that first offers it
([work.md](../spec/work.md) §Starting a step). It completes `engineering:start-check-warns-first` and
`product:checked-at-start`. It merges only once that first minor is cut, so every operator has had a release that warns.

## Change

- With the key unset, work whose person has left no longer starts. `log` stays a choice.
- The settings page, the upgrade page, and a change note say what now stops and how to find it beforehand, for an
  operator who skipped the release that warned too.

## Acceptance

- A hub with the key unset refuses a departed person's claim, and one set to `log` admits it and writes its event.
  Verify with `blizzard:component-test-scoped`.
- In a store migrated from a release that only logged, everything whose person is a member starts. Verify with
  `blizzard:component-test-scoped`.
- The configuration contract is current and the note passes. Verify with `blizzard:config-contract` and
  `blizzard:change-notes`.
