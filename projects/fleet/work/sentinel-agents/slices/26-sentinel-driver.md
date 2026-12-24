---
name: sentinel-driver
depends-on:
  - sentinel-notes
  - sentinel-launch-seam
  - runner-conversation-store
code:
  - blizzard/src/winter_fleet/runner/hub/client.py::IHubClient
  - blizzard/src/winter_fleet/runner/hub/internal/http_hub.py::HttpHubClient
---

# Run one event

Adds the driver that launches a conversation, holds its lease, and carries one event to its close. Delivers the runner
half of `engineering:sentinel-lease`, `product:event-time-limit`, and `product:notes-between-wakes`. Spec
[runner.md](../spec/runner.md#taking-up-a-sentinel) and [wakes.md](../spec/wakes.md#the-lease). Nothing starts a driver
yet.

## Change

- `SentinelDriver` launches with the instructions, the notes, and the wake, confirms the tools, and sends `started` at
  the model's first reply.
- It renews every 20 seconds, stops its own session 100 seconds after the last renewal answered, and keeps the event's
  time limit.
- After the turn it closes the wake and ends the conversation. A start that fails, or gets no reply in 5 minutes, ends
  as a failed start with its detail; a subscription that runs out ends as the usage limit, with the runner's mark set.
- On `notes_conflict` it gives the model both texts once, then keeps the operator's.
- `blizzard-context` states the driver as an exception in `bzh:lane-contract`'s hosting clause.

## Acceptance

- Stepped by hand with a fake clock, one event goes from launch to close, and the first message holds exactly the three
  parts (`blizzard:component-test-scoped`).
- The definition's model, effort, and harnesses decide the session as a graph's would, with no worker profile defined
  (`blizzard:component-test-scoped`).
- An event past its limit has its process group killed and is closed as `time-limit` (`blizzard:component-test-scoped`).
- With the hub silent the session is dead 100 seconds after the last answered renewal, before the lease expires, and a
  409 stops it at once (`blizzard:component-test-scoped`).
- An expired sign-in and a refused model each end as a failed start with the wake still queued; a limit reached
  mid-event closes it as `usage-limit` (`blizzard:component-test-scoped`).
- Tools that do not match end the conversation before `started`, with no `winter` call answered
  (`blizzard:component-test-scoped`).
- A conflict is merged by the same conversation, and a second one keeps the operator's text
  (`blizzard:component-test-scoped`).
- The rule's change passes the context checks (`blizzard-context:markdown-format`, `blizzard-context:markdown-lint`,
  `blizzard-context:reference-lint`).
