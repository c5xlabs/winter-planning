---
name: runner-conversation-store
depends-on:
  - serve-sentinels
code:
  - blizzard/src/winter_fleet/runner/store/schema.py::usage_facts
  - blizzard/src/winter_fleet/runner/usage/recorder.py::UsageRecorder
  - blizzard/src/winter_fleet/runner/store/internal/invariants.py::UsageAttributedOnce
  - blizzard/src/winter_fleet/runner/lifecycle/retention.py::RetentionPrune
---

# The runner's record of a conversation

Adds what a runner keeps about the sentinels it runs, and lets spending belong to one. Delivers the spending half of
`product:runner-limits`. Spec [runner.md](../spec/runner.md#stopping-and-restarting). Nothing writes these rows yet.

## Change

- Adds `sentinel_conversations` and `sentinel_turn_buffer`, pruned by retention with the rest.
- `usage_facts` rows may belong to a conversation in place of a lease. Budget, pace, and the spend ceiling count them,
  and no chunk or lease figure does. Nothing is sent to the hub's chunk usage.
- The check that usage is attributed once covers both kinds of row.

## Acceptance

- A conversation's cost raises the runner's spending and leaves every chunk's and lease's unchanged
  (`blizzard:component-test-scoped`).
- A row with both owners, or neither, is refused by the store (`blizzard:component-test-scoped`).
- The revision migrates existing rows up and down on both databases, and the downgrade drops conversation rows alone
  (`blizzard:component-test-scoped`, `blizzard:postgres-migration-fixtures`, `blizzard:store-contract`).
