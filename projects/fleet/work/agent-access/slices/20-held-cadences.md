---
name: held-cadences
external: github:c5xlabs/winter-fleet#3145
depends-on:
  - run-as-cadences
  - held-chunks
code:
  - blizzard/src/winter_fleet/hub/domain/cadence/services.py::CadenceAuthoring
  - blizzard/src/winter_fleet/hub/domain/garden/routines.py::RoutineAuthoring
  - blizzard/src/winter_fleet/hub/api/scopes.py::edit_scope
---

# Hold changes to a cadence to its reach

Extends the condition to a standing automation's schedule and instructions. Delivers `product:edits-held-to-reach` for
cadences and the routines and scopes they use. Spec
[Changing work that holds access](../spec.md#changing-work-that-holds-access).

## Change

- Editing or enabling a cadence that is not a builder needs `covers`, whichever field changes.
- Editing a routine or a scope that such a cadence uses needs it too, for its own project's.
- The refusal is `outranked-by-work`, as `held-chunks` gives it, and `run_as_editable` agrees with it.
- Retiring takes the gate's verb alone.

## Acceptance

- A person demoted below what their cadence runs as is refused its edit, and the cadence still mints
  (`blizzard:component-test-scoped`).
- A routine or scope used only by builders' cadences is edited as today, and one that a held cadence uses is refused to
  someone not covered (`blizzard:component-test-scoped`).
- A person who is not covered retires the cadence and is refused when they enable it again
  (`blizzard:component-test-scoped`).
