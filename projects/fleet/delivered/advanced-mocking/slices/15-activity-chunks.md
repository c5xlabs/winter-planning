---
name: activity-chunks
external: github:paul-gross/blizzard#2602
depends-on:
  - graphs-gardening-kinds
  - runners-kind
  - backlog-kind
code:
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/chunk_seed.py::compose_chunk
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/lease_seed.py::compose_lease_rows
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/question_seed.py::compose_question
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/decision_seed.py::compose_decision
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/escalation_seed.py::compose_escalation
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/artifact_seed.py::compose_artifact
---

# The activity kind's chunks

Builds the activity kind's chunks in the hub store: every status but `delivering`, with their history and what happened
to them, the activity checks of spec [Domain](../spec/fixture-format.md#domain), and Ingest, Hub items, hub-item
adoption, Invariants, and Batching in [Flows](../spec/fixture-format.md#flows). It delivers the first bullet of
`product:one-world`, the no-work bullet of `product:runner-presence`, and the chunk-adoption exception of
`product:fixture-reconcile`. A chunk's work names the backlog's issues and hub items, its runner a runner of the runners
kind, and its graph may be one the graphs kind posts, such as the human-gated graph a decision needs.

## Change

- Chunks in `not_ready`, `ready`, `running`, `paused`, `waiting_on_human` (questions, or a decision at a human-judged
  node or a runner's gate), `needs_human` (any escalation but `bounce-cap`), `done`, and `stopped` are written as the
  facts the hub derives status from, in batches, with defaults for graph, project, and urgency, `after` prerequisites,
  and work refs naming the work source whose locator is the issue's repository. A chunk the env holds is compared like
  any other record.
- Every history step and the current node carry their own lease epoch, owned by the chunk's runner, or by the hub
  coordinator at a node with `executor: hub`.
- Asset artifacts are written. A done chunk gets its `delivery_landed` row and one `work_item_closures` row per forge
  issue; a done hub item gets a pending close intent the hub's drain closes.
- A chunk whose `work` is one hub item adopts the chunk the hub minted for it and writes its declared status, node, and
  runner onto it; an apply stopped between the two finishes on a rerun.
- Step 3 refuses a node or choice its graph lacks, a runner that does not serve the chunk's project, an open issue
  behind a done or stopped chunk, a decision at a node that is neither human-judged nor among `imposed_by`'s runner's
  `gates`, and a hub-item chunk whose graph, project, or urgency differs from what the hub mints.
- The activity kind's module holds three sub-modules, `delivery`, `self`, and `usage-events`, each refusing its own
  fields with exit 2 as not yet applied until its slice replaces it: pull requests, `git_commit` artifacts, bounces,
  `delivering`, and `bounce-cap` for `delivery`; `runner: self`, `transcript`, and `takeover` for `self`; a chunk's
  `usage` and the fixture's `events` and `generate` for `usage-events`.

## Acceptance

- A fixture with a chunk in each of these eight statuses reads back through the chunks API with each status, node, and
  runner as declared, and the board shows each chunk's issue title, body, and thread (`blizzard-mock:e2e`,
  `web:manual-board`).
- A chunk the env holds, declared with a different status, is reported unreconciled naming `status`, and nothing is
  written for it.
- The applied world passes `blizzard dev check-invariants`.
- A ready chunk in a tenant whose only runners are seeded stays ready across hub passes.
- A chunk adopting a hub item leaves one chunk, not two, in the declared status.
- Each refusal above is made at its file and line before any write; a decision on the starter's human-gated graph at its
  gate node applies, and one at a node no human judges is refused.
- A chunk with a pull request, a `self` chunk, and a chunk with usage are each refused as not yet applied, naming the
  field.
- A second apply writes nothing, and writing N chunks takes one insert per table per batch, read by the round-trip
  counter (`blizzard-mock:unit-test-scoped`).

## Out of scope

- Pull requests, landings, bounces, and `delivering`: `activity-delivery`.
- The env's own runner, its mirror, and transcripts: `activity-self`.
- Usage and the event log, written out or generated: `activity-usage-events`.
