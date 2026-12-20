---
name: step-starts
code:
  - blizzard/src/blizzard/hub/domain/execution/claim.py::ClaimService
  - blizzard/src/blizzard/hub/domain/execution/apply.py::ApplyService
  - blizzard/src/blizzard/hub/domain/execution/release.py::ReleaseService
  - blizzard/src/blizzard/hub/domain/delivery/reconcile.py::FlowLineReconciler
  - blizzard/src/blizzard/hub/domain/operations/restart.py::RestartService
---

# A record of each started step

Records when each visit to a node starts and ends, with nothing judging it yet. It builds `step_starts` of
[work.md](../spec/work.md) §Starting a step and [store.md](../spec/store.md) §Tables, the row `epic:agent-access` keys a
step's grant by. Recording lands before checking so that no visit already under way looks unstarted.

## Change

- A revision adds `step_starts` and a live row for every chunk standing at a node it has started.
- A claim, a transition to a runner's next step, a move the hub makes, and a hub step's first turn each write one row. A
  retry, a resumed session, a runner's own requeue, and a later poll write none.
- The row ends in the transaction that moves the chunk off the node, releases its route, or restarts, stops, completes,
  or deletes it.

## Acceptance

- Each way to start writes one live row, each way to end closes it, and a second start of a live visit writes none.
  Verify with `blizzard:component-test-scoped`.
- After the upgrade, every chunk standing at a started node has one live row, and a ready chunk has none. Verify with
  `blizzard:component-test-scoped` and `blizzard:postgres-migration-fixtures`.
- Two claims racing for a chunk leave one live row. Verify with `blizzard:postgres-uow-concurrency`.
- A crash at any point of a claim or a transition leaves the row agreeing with the route. Verify with
  `blizzard:crash-sweep-ci`.
