---
name: runner-features
external: github:c5xlabs/winter-fleet#3122
depends-on:
  - acts-on-hub-nodes
  - run-as-record
code:
  - blizzard/src/winter_fleet/wire/runner.py::RunnerRegistrationRequest
  - blizzard/src/winter_fleet/hub/domain/runners/registration.py::RunnerRegistration
  - blizzard/src/winter_fleet/hub/domain/execution/eligibility.py::EligibilityCheck
  - blizzard/src/winter_fleet/hub/domain/execution/claim.py::ClaimAdmission
  - blizzard/src/winter_fleet/hub/api/fleet.py::peek_matched_queue
---

# Offer the work only to runners that can serve it

Lets a runner declare what it implements, and keeps work that acts on the hub from a runner that does not. The machine's
owner is never asked about (`product:runners-trusted`, `decision:agent-access/runners-trusted`). Spec
[Which runners may take it](../spec.md#which-runners-may-take-it).

## Change

- `RunnerRegistrationRequest` gains the optional `features`, empty by default, replaced whole at each registration.
- A chunk not run as a builder, whose graph has a node that acts on the hub, is offered only to a runner declaring
  `hub-access`. A claim by any other is refused with the existing reason `capability`.
- The mock hub reads `features` and applies the same rule, and the mock runner can declare them
  (`bzh:wire-change-extends-mock`).
- Builders' work, and other work on graphs with no such node, is offered as it is today. No real runner declares the
  feature yet.

## Acceptance

- The rule asks about the whole graph, and depends on the feature alone, never on the owner of the machine
  (`blizzard:unit-test-scoped`).
- A runner without the feature is neither offered nor granted the chunk, and reads the refusal as it reads `capability`
  today; one that declares it is granted it, whoever its host belongs to (`blizzard:component-test-scoped`).
- A registration that omits the field registers as before, and the contract change is additive
  (`blizzard:component-test-scoped`, `blizzard:contract-drift`, `blizzard:compat`).
- The mock matches the hub's rule (`blizzard-mock:unit-test-scoped`).
