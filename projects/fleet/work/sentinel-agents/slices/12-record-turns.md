---
name: record-turns
depends-on:
  - hand-over-wakes
code:
  - blizzard/src/winter_fleet/hub/store/schema.py::transcript_segments
---

# Keep every turn on the hub

Stores a conversation's turns as they arrive and serves its history. Delivers the hub half of
`engineering:turns-streamed` and `product:every-turn-recorded`. Spec [wakes.md](../spec/wakes.md#runner-and-hub) and
[surfaces.md](../spec/surfaces.md#http). Behind the flag.

## Change

- Adds `sentinel_turns` with the caps of `transcript_segments`, and `/turns`, taken by sequence number for a day after
  the conversation ends.
- Adds the conversation list, with search over the turns' text, and the read of one conversation with its wakes and
  turns, each judged by the conversation's own area.
- A turn may be marked as a compaction, beside its kind. `TurnKind` gains no value.
- A conversation whose runner was lost says it may be incomplete.
- The mock hub and runner gain the call.

## Acceptance

- Turns sent twice or out of order are kept once and read in order, and those arriving after the end are accepted for a
  day and then refused (`blizzard:component-test-scoped`).
- A turn marked as a compaction shows in `compacted_at`, and the transcript wire of a chunk is unchanged
  (`blizzard:component-test-scoped`, `blizzard:compat`).
- A contributor reads a conversation; a member granted only `winter` reads one whose area is `winter` and gets 404 for a
  wider one (`blizzard:component-test-scoped`).
- A sentinel finds an earlier conversation of its own by a word said in it, and none outside its identity's present area
  (`blizzard:component-test-scoped`).
- The mock agrees (`blizzard-mock:unit-test-scoped`).

## Out of scope

- Sending the turns: `send-turns-and-usage`.
