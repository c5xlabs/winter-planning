---
name: run-one-event
external: github:c5xlabs/winter-fleet#3103
depends-on:
  - hold-a-session
  - take-a-sentinel
code:
  - blizzard/src/winter_fleet/runner/store/schema.py::usage_facts
  - blizzard/src/winter_fleet/runner/usage/recorder.py::UsageRecorder
  - blizzard/src/winter_fleet/runner/store/internal/invariants.py::UsageAttributedOnce
  - blizzard/src/winter_fleet/runner/lifecycle/retention.py::RetentionPrune
  - blizzard/src/winter_fleet/runner/hub/client.py::IHubClient
  - blizzard/src/winter_fleet/runner/hub/internal/http_hub.py::HttpHubClient
  - blizzard/src/winter_fleet/runner/lifecycle/restart_resume.py::RestartResume
  - blizzard/src/winter_fleet/runner/lifecycle/session.py::rotation_breach
---

# Run one event on the runner

Adds the driver that launches a conversation, holds its lease, carries one event to its close, and leaves nothing behind
when the runner stops or crashes, with the runner's record of it. Delivers the runner half of
`engineering:sentinel-lease` and `product:event-time-limit`, the lost-runner cases of `product:exclusive-role`, and the
spending half of `product:runner-limits`. Spec [runner.md](../spec/runner.md) and
[The lease](../spec/wakes.md#the-lease). It runs against the mock hub; nothing starts a driver yet.

## Change

- Adds `sentinel_conversations` and `sentinel_turn_buffer`, pruned by retention with the rest.
- `usage_facts` rows may belong to a conversation in place of a lease. Budget, pace, and the spend ceiling count them,
  and no chunk or lease figure does. Nothing is sent to the hub's chunk usage.
- The check that usage is attributed once covers both kinds of row.
- Each run of the model writes a usage row, summed from the transcript when the run was cut short.
- `SentinelDriver` launches with the instructions and the wake, confirms the tools, and sends `started` at the model's
  first reply.
- It renews every 20 seconds, stops its own session 100 seconds after the last renewal answered, and keeps the event's
  time limit.
- After the turn it closes the wake and ends the conversation. A start that fails, or gets no reply in 5 minutes, ends
  as a failed start with its detail; a subscription that runs out ends as the usage limit, with the runner's mark set.
- `blizzard-context` states the driver as an exception in `bzh:lane-contract`'s hosting clause.
- It carries one event for each conversation. When a close answers with a next wake, it ends the conversation as
  `rotated`, and that wake goes back to its place ([the first part](../spec/definition.md#the-first-part)).
- `compaction_window` reaches Claude Code's launch, so one long event is compacted and carried on.
- A conversation given no `hub_access` is not launched, and ends as a failed start.
- Asked to stop, a runner takes no more, lets a turn end within `shutdown_drain_seconds`, and otherwise kills it and
  ends the conversation as `runner-stopped`.
- At start it kills a surviving process group it recorded, checked by pid and start time, and ends each conversation its
  store holds open. None is resumed.

## Acceptance

- A conversation's cost raises the runner's spending and leaves every chunk's and lease's unchanged
  (`blizzard:component-test-scoped`).
- A run killed at its time limit, or with its runner, still counts what it used against the runner's budget
  (`blizzard:component-test-scoped`).
- A row with both owners, or neither, is refused by the store (`blizzard:component-test-scoped`).
- The revision migrates existing rows up and down on both databases, and the downgrade drops conversation rows alone
  (`blizzard:component-test-scoped`, `blizzard:postgres-migration-fixtures`, `blizzard:store-contract`).
- Stepped by hand with a fake clock, one event goes from launch to close, and the first message holds exactly the
  instructions and the wake (`blizzard:component-test-scoped`).
- The definition's model, effort, and harnesses decide the session as a graph's would, with no worker profile defined
  (`blizzard:component-test-scoped`).
- An event past its limit has its process group killed and is closed as `time-limit` (`blizzard:component-test-scoped`).
- With the hub silent the session is dead 100 seconds after the last answered renewal, before the lease expires, and a
  409 stops it at once (`blizzard:component-test-scoped`).
- An expired sign-in and a refused model each end as a failed start with the wake still queued; a limit reached
  mid-event closes it as `usage-limit` (`blizzard:component-test-scoped`).
- Tools that do not match end the conversation before `started`, with no `winter` call answered
  (`blizzard:component-test-scoped`).
- The rule's change passes the context checks (`blizzard-context:markdown-format`, `blizzard-context:markdown-lint`,
  `blizzard-context:reference-lint`).
- With two events queued, each runs in a conversation of its own, in order, and never at the same time in one seat
  (`blizzard:component-test-scoped`).
- A crash at each registered point of the driver leaves, after a restart, no session running, no directory, and the
  conversation ended (`blizzard:crash-sweep-ci`).
- A process that reused the pid is left alone (`blizzard:component-test-scoped`).
- A turn that ends during the drain is closed as finished (`blizzard:component-test-scoped`).

## Out of scope

- Notes: `sentinel-notes`. Several events in one conversation: `work-through-the-queue`.
- Sending turns, and taking sentinels in the tick: `take-up-sentinels`.
