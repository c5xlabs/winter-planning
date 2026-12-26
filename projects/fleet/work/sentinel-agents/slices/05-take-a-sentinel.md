---
name: take-a-sentinel
external: github:c5xlabs/winter-fleet#3101
depends-on:
  - named-lease
  - define-sentinels
code:
  - blizzard/src/winter_fleet/runner/config_keys.py::HOST_REGISTRY
  - blizzard/src/winter_fleet/wire/runner.py::RunnerRegistrationRequest
  - blizzard/src/winter_fleet/runner/lifecycle/registration.py::Registration
  - blizzard/src/winter_fleet/hub/domain/execution/eligibility.py::EligibilityCheck
  - blizzard/src/winter_fleet/runner/hub/client.py::IHubClient
  - blizzard/src/winter_fleet/hub/domain/sweeps/names.py::SweepName
---

# Hand a sentinel to one runner

Lets a runner say which sentinels it serves, and adds the calls by which it takes a seat, keeps it, is handed each event
once, and gives it up. Delivers `engineering:sentinel-binding`, `engineering:sentinel-lease` and
`engineering:wake-queue` on the hub, `engineering:no-hub-model`, and the hub half of `product:event-time-limit`; shaped
by `decision:sentinel-agents/turn-timeout` and `decision:sentinel-agents/handed-over-once`. Spec
[wakes.md](../spec/wakes.md) and [Configuration](../spec/runner.md#configuration). It builds on access-model's start
check (`decision:epics-build-on-parts`). Behind the flag; no runner calls them yet.

## Change

- Adds `runner[].sentinels` and `runner[].sentinel_env` to the host file, seeded, edited, and reported as `projects` is.
- The runner sends `sentinels` at registration while the hub's `sentinels` answer is on, and the hub stores it.
- With the flag off, the runner warns once that the keys are not in use and sends nothing.
- `blizzard-mock`'s runner sends the field and its hub keeps it.
- Adds `sentinel_conversations`, `sentinel_start_failures`, and `/take`, `/renewals`, and `/end` under
  `/api/fleet/sentinels`.
- `take` follows the spec's conditions, but for the one on a changed lifetime scope, which cannot arise yet, read again
  under the seat's lock, and answers why each seat it passed over is waiting.
- Matching a session to a harness is one rule, shared with chunks.
- An offered wake that never started goes back to its place. An end for a failed start holds that runner off the seat
  for the spec's wait.
- The `sentinels` sweep joins the roster, every 15 seconds, and closes a conversation whose lease has expired, marking
  it as lost with its runner.
- Adds `/started` and `/closed`. A started wake never goes back to the queue.
- `closed` answers the next wake, or why to stop. Each call sent again is given its first answer.
- A wake is closed as finished, or cut short by its limit, a lost runner, the subscription, or removal.
- Removing a sentinel ends its running conversation at once and drops its queue.
- `take` answers `hub_access` null until `sentinel-credential` issues it, and a runner launches nothing without one.
- The mock hub serves the calls, and the mock runner makes them.

## Acceptance

- Each kind of entry parses; a duplicate, a project the tenant lacks, and a counting entry without `agents` are refused
  by name (`blizzard:unit-test-scoped`, `blizzard:component-test-scoped`).
- A runner with `projects = []` and one `sentinels` entry starts and registers (`blizzard:component-test-scoped`).
- A registration without the field is stored as serving none (`blizzard:component-test-scoped`).
- With the flag off the file is accepted, the warning is logged once, and the request has no `sentinels`
  (`blizzard:component-test-scoped`).
- The key is an addition to the configuration contract, and the mock agrees with the wire (`blizzard:config-contract`,
  `blizzard:compat`, `blizzard-mock:unit-test-scoped`).
- Many runners taking at once yield one conversation per seat, on both databases (`blizzard:component-test-scoped`,
  `blizzard:postgres-uow-concurrency`).
- A runner serving `winter` is given a project sentinel's wake there, never its wake in `blizzard`, and never a tenant
  sentinel; one serving all projects is given a project created afterwards (`blizzard:component-test-scoped`).
- A tenant sentinel woken in two projects has one conversation, and a project sentinel has two that may be open at once
  (`blizzard:component-test-scoped`).
- A paused sentinel, a person who has left, a harness that cannot run the session, and a runner waiting after a failed
  start are each passed over with that reason (`blizzard:component-test-scoped`).
- 120 seconds after the last renewal another runner takes the seat, and the first one's calls answer 409 `lease-lost`
  (`blizzard:component-test-scoped`).
- An idle `take` stays within the hub's fixed query count however many sentinels exist
  (`blizzard:component-test-scoped`).
- The mock and the wire agree (`blizzard-mock:unit-test-scoped`, `blizzard:service-test-scoped`).
- Five queued wakes are handed over in order, one at a time, to one conversation (`blizzard:component-test-scoped`).
- A wake whose runner is lost before `started` is offered again in its place; after `started` it is closed as
  `runner-lost` and never offered (`blizzard:component-test-scoped`).
- `started` and `closed` sent twice change nothing the second time and answer the same
  (`blizzard:component-test-scoped`).
- Pausing the sentinel, or removing its person, lets the wake in hand close and then answers the matching stop
  (`blizzard:component-test-scoped`).
- A conversation keeps its definition's version when the definition changes, and the next one has the new version
  (`blizzard:component-test-scoped`).
- Every window in these units is swept (`blizzard:crash-sweep-ci`), and the mock agrees
  (`blizzard-mock:unit-test-scoped`).
- A failure in one tenant's pass of the sweep does not stop another's, and a pass with nothing due writes nothing
  (`blizzard:component-test-scoped`).

## Out of scope

- Notes and their conflict: `sentinel-notes`.
- Counting what a sentinel spends: `spend-limit`.
