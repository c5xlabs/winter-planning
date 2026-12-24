---
name: take-a-sentinel
depends-on:
  - named-lease
  - sentinel-standing
  - queue-timed-wakes
  - serve-sentinels
code:
  - blizzard/src/winter_fleet/hub/domain/execution/eligibility.py::EligibilityCheck
  - blizzard/src/winter_fleet/runner/hub/client.py::IHubClient
---

# Hand a sentinel to one runner

Adds the calls by which a runner takes a sentinel's seat, keeps it, and gives it up. Delivers
`engineering:sentinel-lease` on the hub, `engineering:no-hub-model`, and the matching of `product:runner-volunteers`;
shaped by `decision:sentinel-agents/turn-timeout`. Spec [wakes.md](../spec/wakes.md#runner-and-hub). Behind the flag; no
runner calls them yet.

## Change

- Adds `sentinel_conversations`, `sentinel_start_failures`, and `/take`, `/renewals`, and `/end` under
  `/api/fleet/sentinels`.
- `take` follows the spec's six conditions, read again under the seat's lock, and answers why each seat it passed over
  is waiting.
- Matching a session to a harness is one rule, shared with chunks.
- An offered wake that never started goes back to its place. An end for a failed start holds that runner off the seat
  for the spec's wait.
- The sweep closes a conversation whose lease has expired, marking it as lost with its runner.
- The mock hub serves the calls, and the mock runner makes them.

## Acceptance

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
