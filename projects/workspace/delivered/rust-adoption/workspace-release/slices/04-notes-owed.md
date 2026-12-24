---
name: notes-owed
external: github:paul-gross/winter#845
depends-on:
  - note-validation
code:
  - winter-workspace/crates/dev/src/lib.rs::main_to
  - winter-workspace/crates/dev/src/architecture.rs::workflow
---

# Check which changes owe a note

Add the pull-request range check from [Workspace build](../spec.md#workspace-build) for `product:publish-workspace` and
`engineering:release-consumer`. Apply the
[notes owed rules](../../../../../platform/delivered/release-automation/spec.md#cargo-dev-notes) under
`wctx:release-change-notes`.

## Change

- Give `cargo dev notes owed` the base and head commits. Check the range for additions that satisfy ordinary and
  breaking changes, including the ordinary exemption trailer.
- Protect released note ids, locations and metadata while allowing body corrections.
- Supply both revisions in the pull-request job. Branch checks still validate the tree without a pull-request range.

## Acceptance

- `workspace:architecture` exercises scratch histories. A missing note identifies the offending commit. An ordinary
  exemption passes but cannot excuse a breaking change without a breaking note.
- `workspace:architecture` distinguishes correcting a released body from deleting, moving or reclassifying the note, and
  checks that only the pull-request job supplies the range.
- `workspace:manual-gates` confirms the extended dispatcher still reports the expected failures in a scratch checkout.
