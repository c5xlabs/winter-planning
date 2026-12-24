---
name: note-validation
external: github:paul-gross/winter#844
depends-on:
  - epic:platform/release-automation
code:
  - winter-workspace/crates/dev/src/lib.rs::main_to
  - winter-workspace/crates/dev/src/architecture.rs::workflow
---

# Validate committed change notes

Implement the [Workspace note command](../spec.md#workspace-build) for `product:publish-workspace` and
`engineering:release-consumer`. The
[shared note format](../../../../../platform/delivered/release-automation/spec.md#change-note) governs breaking changes
under `wctx:release-change-notes`.

## Change

- Introduce the note reader, `cargo dev notes check`, the contributor reference in `changes/` and the changelog.
- Validate note identity across directories, metadata, body and upgrade instructions. Match released directories to
  stable changelog headings.
- Run validation on branches and pull requests. Keep it read-only.
- Describe the scratch note fixtures under the existing [driver test method](../spec.md#verification-inputs).

## Acceptance

- `workspace:architecture` exercises the driver on scratch trees. Valid released and pending notes pass. Duplicate ids,
  misplaced files, invalid fields, missing upgrade text and absent changelog sections fail with the path and rule.
- `workspace:architecture` checks the workflow runs validation alongside the full gate without a publishing token.
- `workspace:manual-gates` confirms the extended dispatcher still reports the expected failures in a scratch checkout.
