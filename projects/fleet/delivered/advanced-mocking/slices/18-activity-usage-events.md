---
name: activity-usage-events
external: github:paul-gross/blizzard#2605
depends-on:
  - activity-chunks
code:
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/usage_seed.py::compose_usage
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/event_seed.py::compose_event
---

# Usage and the event log in the activity kind

Builds a chunk's usage and the activity kind's event log, written out or generated: the `Usage`, `Event`, `UsageFiller`,
and `EventFiller` writes of spec [Domain](../spec/fixture-format.md#domain) and
[Generated filler](../spec/fixture-format.md#generated-filler), the event keys of
[Keys and references](../spec/fixture-format.md#keys-and-references), and the event message of
[Flows](../spec/fixture-format.md#flows). It delivers the usage and event filler of `product:generated-filler` and
`engineering:bulk-apply` for usage and events. It replaces `activity-chunks`'s `usage-events` sub-module and its interim
refusal.

## Change

- A chunk's usage rows, written out or generated from `every`, `for`, `models`, and `cost_per_call`, are written in
  batches; a row with no cost is written cost-partial.
- Events, written out or generated from `count`, `over`, and `severities`, are written in batches; one with an empty
  message is written with its kind's phrase. An event is keyed by its declared `key`, else by its position, and a
  generated one by its place in the filler's output, each with the apply's prefix. An event the env holds is compared
  like any other record.

## Acceptance

- A generated week of hourly usage gives 168 usage rows with costs in the declared range, and a chunk with a row of no
  cost reads cost-partial through the chunks API (`blizzard-mock:e2e`).
- An event filler of 30 gives 30 events in the declared severities through the hub's events API, and an event with an
  empty message reads its kind's phrase.
- The same fixture applied again writes nothing, and one with another `--seed` gives usage and events of the same shape
  with different values.
- An event the env holds, declared with a different `message`, is reported unreconciled naming `message`, and nothing is
  written for it. An event added at the end of `events` is created on the next apply, and an event with its own `key`
  keeps it when events are inserted before it.
- The same activity applied with `--prefix p1-` and `--prefix p2-` gives two copies of every event.
- Writing N usage rows and N events takes one insert per table per batch, read by the round-trip counter
  (`blizzard-mock:unit-test-scoped`).
- The applied world passes `blizzard dev check-invariants`.
