---
name: activity-self
external: github:paul-gross/blizzard#2604
depends-on:
  - activity-chunks
code:
  - blizzard-mock/src/blizzard_mock/mock_data/internal/runtime_config.py::resolve_runner_id
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/local_pause_seed.py::compose_local_pause
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/lease_seed.py::compose_lease
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/ask_seed.py::compose_ask_park
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/takeover_seed.py::compose_takeover
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/env_binding_seed.py::compose_env_binding
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/transcript_segment_seed.py::compose_transcript_segment
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/transcript_segment_seed.py::compose_final_marker
---

# The env's own runner in the activity kind

Builds the `self` runner of the activity kind: the `self` checks of spec [Domain](../spec/fixture-format.md#domain), the
local pause and runner-store mirror of [Flows](../spec/fixture-format.md#flows), and the transcript of
[Generated filler](../spec/fixture-format.md#generated-filler). It delivers the transcript bullets of
`product:generated-filler` and `engineering:bulk-apply` for the runner store. It replaces `activity-chunks`'s `self`
sub-module and its interim refusal.

## Change

- `self` resolves to the env's own runner, read from `$BZ_RUNNER_RUNTIME`'s host file.
- An apply naming `self` writes the env runner's local pause before its first hub store write, then mirrors each `self`
  chunk into the runner store after it, as `scenario fleet` does: its lease, an ask parked on an open question, and its
  env binding, in batches through the store writer. A runner-store record the env holds is compared like any other.
- A takeover is written open on a `needs_human` `self` chunk.
- A transcript's turns, generated ones followed by the ones it spells out, are written to a session file under the env's
  transcripts root, named by a `transcript_segments` row, one segment per lease; a finalized one is closed with its
  final marker acknowledged.
- Step 3 refuses `transcript` or `takeover` on a chunk not run by `self`.

## Acceptance

- After an apply, the env's runner panel shows a lease parked on an open ask, an escalated lease under an open takeover,
  and a finalized and an open transcript (`web:manual-panel`).
- A transcript of 40 generated turns renders as a conversation with turns from both sides and tool use among them, and
  ends on the turn the fixture spells out.
- The env's runner claims none of the applied ready chunks.
- The applied world passes `blizzard dev check-invariants`, and a second apply writes nothing to either store
  (`blizzard-mock:e2e`).
- A transcript on a chunk run by another runner is refused at its line.
- A transcript the env holds, declared with a different `finalized`, is reported unreconciled naming `finalized`, and
  nothing is written for it.
- Writing N `self` chunks takes one insert per runner-store table per batch, transcript segments included, read by the
  round-trip counter (`blizzard-mock:unit-test-scoped`).
