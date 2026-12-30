---
name: held-bulk-changes
external: github:c5xlabs/winter-fleet#3164
depends-on:
  - held-cadences
  - held-graphs
code:
  - blizzard/src/winter_fleet/hub/domain/config/authoring.py::ConfigAuthoring
---

# Hold files and handovers to the same condition

Closes the two ways of changing many things at once. A configuration file's writes, and a handover's, take the condition
each would take alone, so neither is a way around `product:edits-held-to-reach`. Spec
[Changing work that holds access](../spec.md#changing-work-that-holds-access).

## Change

- Each write in a file's plan is judged by the condition its own act has, and one refusal refuses the file.
- `access-model`'s `hand_over` also needs the actor to cover what each chunk and cadence would run with under its new
  person.
- A record the file leaves unchanged needs nothing.

## Acceptance

- A file that edits a held cadence, its routine, or its graph is refused whole to someone not covered, naming the
  record, and applied for someone who is (`blizzard:component-test-scoped`).
- A tenant admin is refused a handover of work run on behalf of a person to a hub administrator, and allowed one to
  themselves (`blizzard:component-test-scoped`).
