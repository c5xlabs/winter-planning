---
name: cut-notes
external: github:paul-gross/winter#846
depends-on:
  - note-validation
code:
  - winter-workspace/crates/dev/src/lib.rs::main_to
---

# Assemble candidate notes under the stable version

Implement the cut in [Candidate and promotion](../spec.md#candidate-and-promotion) for `product:publish-workspace` and
`engineering:release-consumer`. Use the
[release notes section](../../../../../platform/delivered/release-automation/spec.md#release-notes-section) with the
Workspace installation link under `wctx:release-change-notes`.

## Change

- Validate the stable version and notes before moving pending notes. Regenerate that version's changelog section from
  all its notes, including those already cut for an earlier candidate.
- Put upgrade steps first, then group changes by kind. Include the Workspace install link and the commit range.
- Leave commits and tags to the maintainer. Promotion reuses the candidate's notes.

## Acceptance

- `workspace:architecture` runs the cut in scratch repositories. A second cut incorporates new notes once, preserves
  older releases and keeps breaking upgrade instructions first. An empty cut records no user-visible change.
- `workspace:architecture` rejects invalid notes and prerelease inputs before moving files. The resulting valid tree
  passes the note validator without a new commit or tag.
- `workspace:manual-gates` confirms the extended dispatcher still reports the expected failures in a scratch checkout.
