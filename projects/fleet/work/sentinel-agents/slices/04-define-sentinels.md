---
name: define-sentinels
external: github:c5xlabs/winter-fleet#3100
depends-on:
  - definition-parser
code:
  - blizzard/src/winter_fleet/auth_core/__init__.py::Permission
  - blizzard/src/winter_fleet/hub/auth/permissions.py::ROLE_PERMISSIONS
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/commands.json
  - blizzard/tests/fleet-cli/inventory.py
  - blizzard/src/winter_fleet/hub/store/internal/garden_proposal_store.py::GardenProposalStore.create
  - blizzard/src/winter_fleet/hub/store/internal/garden_proposal_store.py::GardenProposalStore.insert_delivered
  - blizzard/src/winter_fleet/hub/domain/garden/proposals/model.py::GardenProposalAuthoring
---

# Define a sentinel and queue its wakes

Adds sentinels to the hub's store with the routes and commands that define, read, pause, wake, and remove them, and
queues a wake when a proposal is raised. Delivers `product:tenant-defined`, the file half of `product:definition-file`,
the verb of `product:sentinel-verb`, and `engineering:wake-recorded` for proposals. Spec
[definition.md](../spec/definition.md), [Queueing a wake](../spec/wakes.md#queueing-a-wake), and
[surfaces.md](../spec/surfaces.md). It holds to [the first part](../spec/definition.md#the-first-part), and declares the
flag of `decision:sentinel-agents/behind-a-flag`. It builds on access-model's identities and accountable person
(`decision:epics-build-on-parts`).

## Change

- Declares the `fleet` flag `sentinels`, off, and guards these routes with it.
- `sentinel:edit` joins `Permission` and `TENANT_ONLY`, held by `admin`.
- Adds `sentinels`, `sentinel_definitions`, and `sentinel_wake_kinds`, and writes the person a sentinel answers to.
- Adds `GET /`, `PUT /` with `dry_run`, `GET /{id}`, `GET /{id}/definition`, and `PUT /{id}/definition` under
  `/api/sentinels`. The dry run answers the outcome and the faults.
- Defining needs `may_act_as`; changing needs it of the old identity and the new. Seeing one takes `fleet:view` in the
  identity's whole area, and anyone else gets 404.
- An identity a live sentinel acts as is in use.
- A definition that asks for what the first part does not serve is refused with a fault that names the key, at `PUT` and
  in a dry run.
- Adds `sentinel_standing_facts`, `POST /{id}/pause`, `POST /{id}/resume`, and `DELETE /{id}`.
- A removed sentinel frees its name and its identity, and stays readable by id.
- Adds `sentinel_wakes`, `Cause`, and `IWriteWakeRepository.queue`, one insert-select that answers how many it wrote.
  Raising a proposal calls it in its own unit, naming the step that caused it when there is one;
  `GardenProposalStore.create` takes the unit its caller opens, in place of a transaction of its own.
- A wake joins the seat its sentinel's lifetime scope names. A paused sentinel's wakes queue too. No wake is written
  while the flag is off.
- Adds `POST /{id}/wakes`, with a project or an earlier wake to look at again.
- `SentinelView` gives each seat's queue.
- `winter hub sentinel` gains `list`, `show`, `apply`, `get`, `pause`, `resume`, `delete`, and `wake`, listed among the
  commands only the native client has. `apply` sends the text of the instructions file in place of its path, and refuses
  a path outside the definition's folder. With the flag off each exits 1 saying so.

## Acceptance

- A new tenant lists no sentinel (`blizzard:component-test-scoped`).
- A definition given twice answers `created`, then `unchanged`; reading it back as YAML and giving that answers
  `unchanged` too (`blizzard:component-test-scoped`).
- A document with a mistake answers 422 with its faults, and the stored definition and version stay as they were
  (`blizzard:component-test-scoped`).
- A save with an old `ETag` answers 409 (`blizzard:component-test-scoped`).
- A contributor is refused every write; a member granted only `winter` gets 404 for a sentinel whose identity reaches
  the tenant and sees one that reaches only `winter`; someone who may not act as the identity cannot define with it
  (`blizzard:component-test-scoped`).
- With the flag off each route answers 404 naming it (`blizzard:component-test-scoped`, `blizzard:flag-lifecycle`).
- The contracts regenerate as additions (`blizzard:openapi-drift`, `blizzard:store-contract`, `web:client-drift`,
  `blizzard:compat`).
- Each thing the first part refuses is refused at its own key, and nothing is stored (`blizzard:component-test-scoped`).
- Pausing shows who paused it and when, and resuming clears it (`blizzard:component-test-scoped`).
- A removed sentinel leaves the list, its name can be used again, and its identity can be removed
  (`blizzard:component-test-scoped`).
- A contributor who can see the sentinel is refused each act (`blizzard:component-test-scoped`).
- A raised proposal queues one wake for a sentinel declared for it and none for one that is not, with its subject and
  causing step (`blizzard:component-test-scoped`).
- A unit that rolls back leaves no wake, and a fact replayed without writing a row queues none
  (`blizzard:component-test-scoped`).
- An event in `blizzard` wakes no sentinel whose identity reaches only `winter` (`blizzard:component-test-scoped`).
- A crash at any point in the unit leaves the proposal and its wakes both written or both absent
  (`blizzard:crash-sweep-ci`).
- A wake by hand joins the queue behind what waits there; `again` carries the earlier wake's subject; a project sentinel
  without `project` is refused (`blizzard:component-test-scoped`).
- `get --yaml` given to `apply -` answers `unchanged`, and a faulty file exits non-zero and prints each fault with its
  path (`blizzard:component-test-scoped`).
- `../secret.md` as the instructions is refused and never read (`fleet-cli:slice`).
- A sentinel is defined, woken, paused, and removed through the built client against a real hub (`fleet-cli:full`), and
  the Python client's contract is unchanged (`blizzard:cli-contract`).

## Out of scope

- Handing sentinels over with a person's work: `sentinel-handover`.
- The other events: `queue-other-events`. Intervals: `queue-interval-wakes`.
- The dry run's `runners` and `acts_with`, and each seat's state: `seat-states`.
