# Blizzard monorepo foundation decisions

## Affected suites and existing shards (decision:monorepo-foundation/affected-ci)

**Decider:** product owner

Use Moon's affected-task query to produce job outputs that GitHub Actions reads before expanding its test matrices. Keep
the existing pytest and weighted Playwright sharding for selected suites, and accept a skipped suite in the required
check only when the selection job succeeded and explicitly marked it unaffected.

## Flat project directories (decision:monorepo-foundation/project-layout)

**Decider:** product owner

Give each app, shared library, and generated OpenAPI spec a direct child directory under `projects/` in Blizzard, with
shared workspace configuration and cross-project tests at the root. Adopt Moon in the current layout first, then move
the existing Python and Angular projects in a separate change so packaging can be checked against the baseline.

## Separate OpenAPI projects during the rewrite (decision:monorepo-foundation/openapi-projects)

**Decider:** product owner

Keep the Python-generated specs in `projects/blizzard-hub-api/` and `projects/blizzard-runner-api/` and the Go-generated
specs in `projects/hub-api/` and `projects/runner-api/` so each implementation reports the API it serves. Compare the
specs and run the same Rust CLI against both implementations before switching client generation to the Go spec for each
API.

## Mise for tool versions (decision:monorepo-foundation/tool-versions)

**Decider:** product owner

Keep Mise to install the pinned tools used locally and in CI, including tools needed only by particular checks. This
reuses Blizzard's existing bootstrap while Moon takes over task orchestration.

## Moon for repository-wide task orchestration (decision:monorepo-foundation/task-orchestration)

**Decider:** product owner

Use Moon for the Blizzard repository's project and task graph so Python, Rust, Go, and Angular can be modeled directly
without treating every component as an npm package, and use it to replace the tasks currently run by Mise. Native build
tools keep building their projects, and language-specific checks complement Moon's project boundary rules where the
graph cannot see an import.
