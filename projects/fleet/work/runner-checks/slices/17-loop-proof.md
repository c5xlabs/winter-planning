---
name: loop-proof
depends-on: [enable-mint]
---

# Prove the build, check and repair loop

Exercise [execution](../spec/execution.md) and [report](../spec/report.md) across daemons for `product:check-routing`,
`product:check-artifact` and `product:empty-selection` under `engineering:visit-result` and
`engineering:failure-boundary`.

## Change

- Add a service journey with two linked repositories, workspace lint, a failing override and an agent repair.
- Add a real-hub board journey through the two accepted report versions.

## Acceptance

- `blizzard:service-test-scoped` (`service-fleet`, `service/fleet/check-handoff.spec.ts`): with dirty work, trigger
  authored, intended and follow-latest migrations into shell. Verify escalation keeps the original binding and edits,
  with no verification in a replacement environment (`engineering:workspace-binding`).

- `blizzard:service-test-scoped` (`service-fleet`, `service/fleet/check-loop.spec.ts`): a deterministic agent leaves
  dirty files, reads the failed shell evidence, repairs them and reaches review after a fresh pass. Verify both
  versions, no shell model call and no hub execution.
- `blizzard:service-test-scoped` (`service-fleet`, `service/fleet/check-loop.spec.ts`): a failed prerequisite bypasses
  the agent; a project without definitions and a clean changed-only project both take the pass edge with
  `No checks run`.
- `blizzard:ui-scoped` (`ui/check-reports.spec.ts`): navigate to the failed and passing visits on a real hub with a
  runner. Inspect both streams without confusing the earlier result with the latest.
