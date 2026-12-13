---
name: board-evidence
depends-on: [node-mode, report-contract]
code:
  - blizzard/web/projects/hub/src/app/graphs/graph-node-table.ts::GraphNodeTable
  - blizzard/web/projects/hub/src/app/board/chunk/artifact-view.ts::ArtifactView
  - blizzard/web/projects/hub/src/app/board/chunk-dock/chunk-artifacts.ts::ChunkArtifacts
---

# Inspect shell nodes and their reports

Render [graph Interfaces](../spec/graph.md#interfaces) and [report consumers](../spec/report.md#flows) for
`product:runner-modes`, `product:check-artifact` and `product:output-tail` under `engineering:visit-result`.

## Change

- Show shell names, checks and destinations without agent controls. Present node reports by visit.
- Render literal per-target diagnostics with exit status, timeout, truncation and distinct workspace labels.

## Acceptance

- `web:unit-test-scoped` (project `hub`, `**/graphs/graph-node-table.spec.ts`, `**/board/**/artifact-view.spec.ts`):
  fixtures cover empty, noisy, same-name and workspace rows, markup as literal text, and legacy graph and asset
  rendering.
