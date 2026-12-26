---
name: config-apply-verbs
external: github:c5xlabs/winter-fleet#3080
depends-on:
  - narrowed-reads
code:
  - blizzard/src/winter_fleet/hub/api/config.py::_apply
  - blizzard/src/winter_fleet/hub/domain/config/authoring.py::ConfigAuthoring
  - blizzard/src/winter_fleet/hub/domain/config_apply/service.py::ConfigApplication
---

# A configuration file needs each change's verb

Judges a configuration file by the verb of everything it would change. It delivers that rule of `product:verbs`, and
keeps hidden names hidden, from [surfaces.md](../spec/surfaces.md) §Applying a file.

## Change

- The route takes `fleet:view` in any area. After planning and before the transaction opens, each planned change, the
  landing order included, is judged by its own verb and area.
- One missing verb writes nothing and answers with every one missing.
- A section the caller may neither read nor change is refused before any name in it is looked up, and a hidden record
  answers as a missing one.
- The errors that name an unknown forge, credential, urgency, or project, which come before the plan, tell the caller
  nothing the section's own refusal would not.
- An admin's files apply as before.

## Acceptance

- A file that changes a credential and a routine, from a caller with `config:edit` and not `routine:edit`, changes
  neither and names `routine:edit` and its area. Verify with `blizzard:component-test-scoped`.
- A census fails a kind of record with no verb. Verify with `blizzard:unit-test-scoped`.
- A cadence made to promote also needs `chunk:control`, and a record left unchanged needs nothing. Verify with
  `blizzard:component-test-scoped`.
- A caller granted only `winter` gets the same answer for a hidden project, credential, or repository as for one that
  does not exist. Verify with `blizzard:component-test-scoped`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
- A file whose entry names no project is planned in the only project a `winter`-only member sees, and in a tenant-wide
  member's case as before. Verify with `blizzard:component-test-scoped`.
