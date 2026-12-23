---
name: step-starts
external: github:c5xlabs/winter-fleet#2993
code:
  - blizzard/src/winter_fleet/hub/domain/execution/claim.py::ClaimService
  - blizzard/src/winter_fleet/hub/domain/execution/apply.py::ApplyService
  - blizzard/src/winter_fleet/hub/domain/execution/release.py::ReleaseService
  - blizzard/src/winter_fleet/hub/domain/delivery/reconcile.py::FlowLineReconciler
  - blizzard/src/winter_fleet/hub/domain/operations/restart.py::RestartService
  - blizzard/src/winter_fleet/hub/domain/execution/detach.py::DetachService
  - blizzard/src/winter_fleet/hub/delivery/hub_node.py
---

# A record of each started step

Records when each visit to a node starts and ends, with nothing judging it yet. It builds `step_starts` of
[work.md](../spec/work.md) §Starting a step and [store.md](../spec/store.md) §Tables, the row `epic:agent-access` keys a
step's grant by. Recording lands before checking so that no visit already under way looks unstarted.

## Change

- A revision adds `step_starts` and a live row for every chunk standing at a node it has started. `user_id` stays null.
- A claim, a transition to a runner's next step, a move the hub makes, and a hub step's first turn each write one row. A
  retry, a resumed session, a runner's own requeue, and a later poll write none.
- The row ends in the transaction that moves the chunk off the node, releases its route, or restarts, stops, completes,
  or deletes it. The store writes that do so end it themselves.

## Acceptance

- Each way to start writes one live row, each way to end closes it, and a second start of a live visit writes none.
  Verify with `blizzard:component-test-scoped`.
- After the upgrade, every chunk standing at a started node has one live row. A ready chunk, one at a gate, one waiting
  to land with no turn yet, and one detached during a hub step and not run since have none. Verify with
  `blizzard:component-test-scoped` and `blizzard:postgres-migration-fixtures`.
- A census of the store writes that release a route or move a chunk fails one that leaves a live row behind. Verify with
  `blizzard:unit-test-scoped`.
- Two claims racing for a chunk leave one live row. Verify with `blizzard:postgres-uow-concurrency`.
- An upgrade stopped between making the table and filling it, and run again, ends as an unbroken one does. Verify with
  `blizzard:component-test-scoped`.
- A crash at any point of a claim or a transition leaves the row agreeing with the route. Verify with
  `blizzard:crash-sweep-ci`.
- The store contract is current. Verify with `blizzard:store-contract`.
