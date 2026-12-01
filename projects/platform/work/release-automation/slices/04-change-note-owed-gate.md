---
name: change-note-owed-gate
external: github:c5xlabs/winter#39
depends-on:
  - change-note-check
code:
  - winter/.github/workflows/check.yml::jobs
---

# Fail pull requests that owe a change note

Add `cargo dev notes owed` and run it on every pull request, so a user-visible change cannot land without its note.
Delivers the pull-request check of `engineering:release-notes` with the `owed` command in
[`cargo dev notes`](../spec.md#cargo-dev-notes).

## Change

- `cargo dev notes owed <base> <head>` applies the owed rules to the commits in the range.
- `check.yml` gains a `notes-owed` job on `pull_request` that runs it from the pull request's base to its head, with
  read-only permissions and no secrets.
- Pushes to `master` run `cargo dev notes check` through `cargo dev check` but not the owed gate.

## Acceptance

- Fixture repositories prove: a `feat` commit with no note added fails; the same commit with a note passes; a `fix`
  commit with `Change-Note: none` passes; a `feat!` commit with only a `breaking: false` note fails; a range that edits
  a released note's frontmatter, renames it, or deletes it fails; a range of `docs` and `test` commits passes with no
  note; a `perf` commit with no note fails; a commit with a `BREAKING CHANGE:` footer and only a `breaking: false` note
  fails; a range that corrects only a released note's body passes.
- Each failure line names the commit's short sha, its subject, and the rule.
- The `notes-owed` job appears on a pull request and passes on one that owes nothing.
