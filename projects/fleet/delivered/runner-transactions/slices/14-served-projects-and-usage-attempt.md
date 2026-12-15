---
name: served-projects-and-usage-attempt
depends-on:
  - runner-unit-of-work
code:
  - blizzard/src/blizzard/runner/store/internal/projects_answer_store.py::ServedProjectsStore.record_served_projects
  - blizzard/src/blizzard/runner/store/internal/host_lane_store.py::HostLaneStore.record_host_external_usage_attempt
  - blizzard/src/blizzard/runner/lifecycle/registration.py::Registration
  - blizzard/src/blizzard/runner/usage/external_usage_sample.py::ExternalUsageAttemptLane
external: github:paul-gross/blizzard#2753
---

# Served projects and usage attempt

Hands the last two cross-area writes to the domain. Delivers the served-projects and external-usage rows of
`engineering:adapters-stay-apart`. Spec [adapters.md](../spec/adapters.md#multi-concept-methods) and
[adapters.md](../spec/adapters.md#cross-kind-writes).

## Change

- `IRunnerIdentityStore` gains `record_projects_answered(at, *, transaction=None)`; registration composes it with
  `record_served_projects` in one unit, which stops writing `runner_identity`.
- `ExternalUsageStore` gains `record_attempt_sample` and `HostLaneStore` gains `enqueue_host_report`, split from
  `record_host_external_usage_attempt`, which is removed; the external usage sample composes the two in one unit.

## Acceptance

- `ServedProjectsStore` writes no `runner_identity` row and `HostLaneStore` no `external_usage_samples` row
  (`blizzard:unit-test`).
- A registration that raises after its served-projects write leaves `projects_answered_at` unchanged
  (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).
- A runner host seeded by the last released build migrates onto this build, runs, and reports no invariant breach
  (`blizzard:rehearsal`).
