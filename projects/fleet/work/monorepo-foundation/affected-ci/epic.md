---
epic: monorepo-foundation/affected-ci
refinement: outline
status: planned
---

# Run only affected CI suites

Part of `initiative:monorepo-foundation`.

## The problem

An engineer changing a runner panel or CLI waits for unrelated tests whose inputs did not change. Sharding speeds up
those suites once they start, but it does not prevent a workflow from starting every shard.

## The outcome

CI starts suites whose inputs or dependencies changed and reports which suites it deliberately skipped. A shared API
change still selects its consumers, even when their source files are unchanged. A leaf change, such as a runner panel
edit, can skip unrelated Python unit tests while still running a UI test that starts a Python daemon.

Selected Python and Playwright suites keep their existing sharding. Start with Playwright's current project groups and
compare the selected suites with the existing full checks before making skips part of the gate. Split a suite further
when the group can run independently and the timings show a benefit.

## Depends on

`epic:monorepo-foundation/moon-adoption` supplies the tasks and inputs CI uses to select suites.
