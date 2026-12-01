---
name: change-note-check
external: github:c5xlabs/winter#38
code:
  - winter/crates/test-harness/src/bin/winter-dev/main.rs::parse
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::all
---

# Validate change notes on every gate run

Add the `changes/` directory and `cargo dev notes check`, the seam the owed gate and the cut build on. Delivers the note
record of `engineering:release-notes` with the [change note](../spec.md#change-note) contract and the `check` command in
[`cargo dev notes`](../spec.md#cargo-dev-notes), under `decision:release-policy-baseline` and
`decision:release-automation/per-repo-release-tooling`.

## Change

- `changes/README.md` documents the note format for contributors; `changes/unreleased/` is absent until the first note.
- `cargo dev notes check` validates every note and the `CHANGELOG.md` section of each released directory, and joins the
  operation list `cargo dev check` runs; `context/tooling/development.md` lists it.
- The `rumdl` configuration drops the first-line heading rule for `changes/**`, because a note body has no title.
- Nothing yet owes a note, and nothing assembles one.

## Acceptance

- Unit tests accept a note of each kind, a `breaking: true` note with `## Upgrade`, a `removed` note with `## Upgrade`,
  and a tree with no `changes/unreleased/`.
- Unit tests reject, each with a line naming the path and rule: a stem breaking the id pattern, an id over 60
  characters, a repeated id, a missing `kind`, an unknown field, `breaking: true` on `added`, a missing `## Upgrade` on
  a breaking or `removed` note, another heading, an empty body, a file outside `changes/README.md` and the two note
  directories, and a released directory with no `CHANGELOG.md` section.
- `cargo dev check` fails on a fixture tree holding one invalid note and names it.
- `cargo dev check`, including its `dprint` and `rumdl` gates, passes on a tree holding one valid note of each kind.
