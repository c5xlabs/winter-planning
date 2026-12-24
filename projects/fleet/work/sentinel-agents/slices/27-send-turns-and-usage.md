---
name: send-turns-and-usage
depends-on:
  - sentinel-driver
  - record-turns
  - spend-limit
code:
  - blizzard/src/winter_fleet/runner/harness/transcript.py::NormalizedTurn
  - blizzard/src/winter_fleet/runner/harness/claude_code/normalizer.py::NORMALIZER_VERSION
---

# Send turns and spending as they happen

Sends a conversation's turns and the cost of each run to the hub while it works. Delivers `engineering:turns-streamed`
for `product:every-turn-recorded`, and the marks `product:bounded-conversation` shows. Spec
[runner.md](../spec/runner.md#the-session) and [surfaces.md](../spec/surfaces.md#http).

## Change

- The driver reads turns through the harness's own transcript source and sends each as it ends, whatever
  `transcripts.ship` says. Turns not accepted wait in the runner's store and are sent again for a day.
- Each run of the model writes a usage row and is sent once, summed from the transcript when the run was cut short.
- Each normalizer marks the turn that holds a compaction's summary. Chunk transcripts are sent as before.

## Acceptance

- With `transcripts.ship` off, a sentinel's turns reach the hub while its turn is still running
  (`blizzard:component-test-scoped`).
- A hub that is down delays neither the session nor its close of the event, and every turn arrives once it is back,
  after a restart too (`blizzard:component-test-scoped`).
- A killed run still sends its cost (`blizzard:component-test-scoped`).
- A compaction in each harness's recorded transcript is marked, and the chunk transcript made from it is the same as
  before (`blizzard:unit-test-scoped`).
