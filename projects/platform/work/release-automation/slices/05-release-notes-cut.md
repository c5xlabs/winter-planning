---
name: release-notes-cut
external: github:c5xlabs/winter#40
depends-on:
  - change-note-check
---

# Assemble release notes at the cut

Add `cargo dev notes cut`, which files the unreleased notes under a version and writes that version's `CHANGELOG.md`
section. Delivers the assembly of `engineering:release-notes` and the upgrade-notes-first and browser-download parts of
`product:shared-release-path` and `product:publish-platform-release`, with the `cut` command in
[`cargo dev notes`](../spec.md#cargo-dev-notes) and the [release notes section](../spec.md#release-notes-section).

## Change

- `cargo dev notes cut <X.Y.Z>` moves `changes/unreleased/*.md` into `changes/<X.Y.Z>/` and rewrites the `## X.Y.Z`
  section of `CHANGELOG.md`, creating the file on the first cut.
- The section holds upgrade notes first, then notes by kind, the Installing paragraph, and the collapsed commit list.
- Running the cut again for the same version adds the notes landed since and regenerates only that section.
- The `rumdl` configuration allows `details` and `summary` in `CHANGELOG.md`, and `cut` writes output `dprint` leaves
  unchanged.

## Acceptance

- On a fixture repository with notes of three kinds, one breaking, the section lists the breaking note's upgrade body
  first, omits kinds with no notes, links Install, and lists every commit since the previous stable tag through `HEAD`.
- On a fixture repository with no stable tag, the commit list holds every commit reachable from `HEAD`.
- A commit subject containing an HTML element is written inside a code span, and `rumdl` passes on the section.
- A second cut for the same version after one more note lands moves only that note and leaves every other section of
  `CHANGELOG.md` byte-identical.
- A cut with no unreleased notes writes a section saying the release carries no user-visible change, creates no
  `changes/<X.Y.Z>/`, and leaves `cargo dev notes check` passing.
- `cut` rejects `0.1.0-rc.1` and a tree with an invalid note, writing nothing.
- `cargo dev check`, including its `dprint` and `rumdl` gates, passes on the tree `cut` leaves, and `cut` makes no
  commit and no tag.
