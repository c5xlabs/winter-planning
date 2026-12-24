---
name: release-body
external: github:paul-gross/winter#852
depends-on:
  - tag-checks
---

# Render installation instructions for the announcing repository

Add the [release body job](../spec.md#distribution) for `product:publish-workspace`,
`product:rehearse-workspace-release` and `engineering:fork-publication`. Follow the
[fork instructions](../spec.md#fork-rehearsal) under `decision:platform/component-install/workspace-rehearsal`.

## Change

- Replace the unpublished tap hint with the exact Workspace install command. Name the fork on a rehearsal page and scope
  its override to that install alone.
- Show how to confirm the reported repository and run from its reported home without fetching on a miss. Cover both the
  explicit offline route and the earlier launcher's disposable project selection.
- Edit only the announcing repository's release. Preserve the notes, downloads and provenance instructions. Skip an
  unchanged edit and report a failed read or write.

## Acceptance

- `workspace:architecture` compares rendered bodies using fake GitHub replies. Official instructions use no override.
  Rehearsal instructions name the exact fork and candidate. Repeating either edit makes no second write.
- `workspace:architecture` exercises the rendered instructions with a stand-in launcher. A failed install stops before
  launch. A missing rehearsal entry fails without an official fetch, even when that version exists upstream.
