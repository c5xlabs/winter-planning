---
name: setup-editor
depends-on: [definition-api]
code:
  - blizzard/web/projects/hub/src/app/setup/repositories/repository-detail.ts::RepositoryDetail
  - blizzard/web/projects/hub/src/app/setup/projects/project-detail.ts::ProjectDetail
---

# Edit checks in Setup

Build the editor in [Interfaces](../spec/definitions.md#interfaces) for `product:repository-checks`,
`product:link-checks` and `product:workspace-checks`, respecting `engineering:definition-scope`.

## Change

- Bind one editor to repository, link and workspace collections with source labels and owner-specific actions.
- Validate before saving, preserve drafts on conflict and refresh inherited rows after base edits.

## Acceptance

- `web:unit-test-scoped` (project `hub`, `**/setup/**/check-editor.spec.ts`): invalid slugs send no request; stale edits
  retain input, field problems appear inline, workspace policy is hidden and viewers cannot mutate.
- `blizzard:ui-scoped` (`ui/check-setup.spec.ts`): create a base command, override and remove it on one link, add a
  link-only check and a same-name workspace check; verify effective rows in both projects.
