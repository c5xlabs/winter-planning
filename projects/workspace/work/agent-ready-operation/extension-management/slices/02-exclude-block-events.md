---
name: exclude-block-events
external: github:paul-gross/winter#572
code:
  - winter-workspace/crates/core/src/workspace_exclude.rs::Finalized
  - winter-workspace/crates/core/src/workspace_exclude.rs::finalize
  - winter-workspace/crates/core/src/bootstrap.rs::Action
  - winter-workspace/crates/core/src/bootstrap.rs::text
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
---

# Report each exclude block `ws init` creates, updates, or removes

Adds `BlockChange` and the `changes` of `Finalized::Updated`, the three `ExcludeBlock*` actions with their wire names
and text, and their emission in bare `ws init`. Builds [activation.md](../spec/activation.md), Report events (the
`ExcludeBlock*` rows) and Text (the three `exclude_block_*` lines), under
`decision:agent-ready-operation/reconciliation-report`. Delivers the exclude-block half of the first two acceptance
bullets of `product:extension-reconciliation`: each block a run creates, updates, or removes is reported, and an
unchanged repeat reports none.

## Change

- `Finalized::Updated` gains `changes: Vec<(String, BlockChange)>`, `enum BlockChange { Created, Updated, Removed }`:
  each slash-free block other than `winter-config` whose lines differ from the file before, the new file's blocks in its
  order, then the removed blocks in the old file's order.
- `Action` gains `ExcludeBlockCreated`, `ExcludeBlockUpdated`, `ExcludeBlockRemoved`, wire names
  `exclude_block_created`, `exclude_block_updated`, `exclude_block_removed`, and the stdout rows
  `[<repo>] exclude block <detail> created`, `updated`, `removed` through `bootstrap::text`.
- Bare `ws init`, after its `WorkspaceExcludesUpdated` event, emits one `ExcludeBlock*` event per change, repo
  `winter-extensions`, location the exclude file, detail the block name; also on the path where the standalone target is
  skipped and `finalize` runs alone.
- `ws prune`'s `reaggregate` still emits its single `workspace_excludes_updated` and no `ExcludeBlock*` event.
- Recorded scenarios: the reference emits none of these events, so each scenario whose `ws init` step now changes an
  extension block registers `decision:agent-ready-operation/reconciliation-report` with an `expected/` for that step:
  `ws-init/first-run`, `repeat-run`, `excludes-appended-once`, `linked-worktree-root`, `standalone-removed`, and
  `ws-prune/dry-run`, `force-strips-block`. `ws-prune/stale-directory-retained` already registers
  `decision:parallel-workspaces/workspace-bootstrap/prune-retention`, and a scenario names one decision, so its setup
  `ws init` step reports in text, which replay does not compare, and it is recorded again.

## Acceptance

- Component tests of `finalize`: adding an eligible block reports `Created`; changing an eligible block's path line
  reports `Updated`; dropping one reports `Removed`; two added and one removed come in the new file's order, then the
  removed one; a change to `winter-config` alone is `Unchanged`; a `winter-dir/<env>` block is never listed.
- Component tests of bare `ws init` with `--json`: a first run with one standalone emits `workspace_excludes_updated`
  then `exclude_block_created` naming it; an unchanged repeat emits neither; removing the standalone's entry emits
  `workspace_excludes_updated` with `cleared`, then `exclude_block_removed`, with the standalone target skipped.
- A unit test of `bootstrap::text`: each of the three actions renders its row on stdout.
- A component test: `ws prune --force` whose refresh strips a block emits `workspace_excludes_updated` alone.
- Every recorded scenario replays, the ones listed above under their registered decision.
- `cargo dev gate full` exits 0.

## Out of scope

- `AgentsWinterUpdated`: `context-file`.
- The extension lines a block holds: `exclude-lines-wiring`.
