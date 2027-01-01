---
name: spend-limit
external: github:c5xlabs/winter-fleet#3198
depends-on:
  - take-up-sentinels
---

# Count and limit what a sentinel spends

Records each run of the model and pauses a sentinel that reaches its daily limit. Delivers
`product:sentinel-spend-limit`. Spec [wakes.md](../spec/wakes.md#spending). Behind the flag.

## Change

- Adds `sentinel_invocations` and `/invocations`, taken once by id for a day after the conversation ends.
- `SentinelView` gains what was spent over the last day.
- At a close over the limit, the sentinel is paused with the amount, and every seat stops after its event in hand.
  Resuming starts the count again.
- The mock hub and runner gain the call.
- The driver sends each run of the model once, summed from the transcript when the run was cut short.
- A definition with `spend_limit_usd_per_day` is no longer refused.

## Acceptance

- A sentinel limited to ten dollars that reaches it closes its wake, shows as paused by its limit with the amount, and
  goes on queuing (`blizzard:component-test-scoped`).
- Spending on two runners, and by two projects' conversations, counts together (`blizzard:component-test-scoped`).
- The spending of an event cut short counts, and an invocation sent twice counts once
  (`blizzard:component-test-scoped`).
- A cost the harness did not report is estimated as a chunk's cap estimates it, and a sentinel with no limit is never
  paused by one (`blizzard:component-test-scoped`).
- The mock agrees (`blizzard-mock:unit-test-scoped`).
- A killed run still sends its cost (`blizzard:component-test-scoped`).
