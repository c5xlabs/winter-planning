---
name: seat-states
external: github:c5xlabs/winter-fleet#3199
depends-on:
  - spend-limit
  - change-lifetime-scope
---

# What each sentinel is doing

Answers, for each seat, whether the sentinel sleeps, works, or waits, and why. Delivers the state shown in
`product:manage-sentinels`, `product:runner-volunteers`, and `product:runner-limits`. Spec
[wakes.md](../spec/wakes.md#why-a-seat-is-waiting) and [surfaces.md](../spec/surfaces.md#http). Behind the flag.

## Change

- `SentinelView` gains `seats`: state, the wake in hand, the last wake, the next interval, and the queue.
- A waiting seat gives the first reason in the spec's table, derived on read from what runners report.
- The dry run answers the runners that could serve the definition and what its identity may do.

## Acceptance

- Each row of the table is shown for its case and not for the one above it (`blizzard:component-test-scoped`).
- A seat whose runners are all held back names each one, its lever, and until when (`blizzard:component-test-scoped`).
- With no runner serving it, a seat with queued wakes says so (`blizzard:component-test-scoped`).
- Listing sentinels takes a fixed number of queries however many seats there are (`blizzard:component-test-scoped`).
- A dry run writes nothing (`blizzard:component-test-scoped`).
