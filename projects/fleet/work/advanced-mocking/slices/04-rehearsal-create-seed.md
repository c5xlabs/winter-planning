---
name: rehearsal-create-seed
external: github:paul-gross/blizzard#2591
code:
  - blizzard/tests/rehearsal/journey.py::Rehearsal.seed_the_baseline
---

# Seed the upgrade rehearsal through `create`

Moves `blizzard:rehearsal`'s baseline seed off `scenario fleet` and onto the baseline mock's `create` verbs, as the
`tests/rehearsal/journey.py` row of spec
[Workspace and harness changes](../spec/starter-package.md#workspace-and-harness-changes) says, under
`decision:advanced-mocking/rehearsal-seeding`. It is what lets `scenario-retirement` remove `scenario` for
`product:scenario-retirement` without breaking the rehearsal of any supported release, before or after the removal. It
needs nothing else from this epic: every supported release's blizzard-mock already ships the `create` verbs.

## Change

- `Rehearsal.seed_the_baseline` runs a fixed sequence of the baseline mock's `blizzard-mock-data create` verbs in place
  of `scenario fleet`, each pointed at the leg's hub store, SQLite or Postgres, or at the seed host's runner store. The
  hub store gets a runner, a graph, and chunks with their leases, questions, decisions, escalations, bounces, artifacts,
  usage, and events; the seed host's runner store gets leases, usage, a local pause, and transcript segments under the
  seed host's runner id.
- The seeded set the walk holds to stays whatever tables the seed wrote. The runner-store asks, takeovers, env bindings,
  and outbound facts that only `scenario fleet` wrote leave it.
- Where the mock comes from is unchanged: the baseline's own tag, or `master` when it has none, and the sibling worktree
  locally. `blizzard-context`'s `verification/blizzard/commands/rehearsal.md` names no seeding verb and stays as
  written.

## Acceptance

- `blizzard:rehearsal` passes against every supported release, with each baseline seeded through its own mock's `create`
  verbs, on the SQLite and the Postgres hub store.
- After step 1, the hub store holds seeded chunks with a lease, a question, a decision, an escalation, a bounce, an
  artifact, usage, and an event, and the seed runner store holds a lease, usage, a local pause, and a transcript
  segment; step 1 fails, naming the table, when one of them is empty. The walk down loses none of them.
- Nothing under `tests/rehearsal/` calls `scenario`; `blizzard:lint` and `blizzard:typecheck` pass.

## Out of scope

- Removing `scenario`: `scenario-retirement`.
