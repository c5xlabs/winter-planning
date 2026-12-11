---
name: codebase-kind
external: github:paul-gross/blizzard#2600
depends-on:
  - shell-people
  - forge-seed-routes
---

# The codebase kind

Builds the codebase kind: its rows of spec [System](../spec/fixture-format.md#system) and
[Keys and references](../spec/fixture-format.md#keys-and-references), and the repository comparison of
[Report](../spec/fixture-format.md#report). It serves `product:fixture-modules`, `product:fixture-reconcile`, and
`product:fixture-targets`. A commit's `author` names a person of the apply, which `shell-people` writes.

## Change

- A codebase fixture creates its repository and history through `POST /_seed/repos`, its commit authors resolved to the
  apply's people. Step 4 compares a repository the forge holds through the same route with `check`, which writes
  nothing: one with the same history is left unchanged; one with a different history, the forge's `409`, is reported
  unreconciled naming `history`, and nothing is written for it.
- A codebase in the same apply as a prefixed shell repository of the same name stands in for the one initial commit that
  repository otherwise gets.
- `--prefix` rewrites `repo.name`.

## Acceptance

- A codebase applied to an env leaves its history readable through the forge's commit routes, oldest first, with its
  authors and files; a second apply leaves it unchanged (`blizzard-mock:e2e`).
- A changed history under the same repository is reported unreconciled naming `history`, and nothing is written for it.
- `fixture check` reports a changed history and creates no repository.
- A prefixed shell and a codebase for its repository, applied together, give one forge repository holding the codebase's
  history and no extra commit.
- Two prefixed copies give two forge repositories, each with the history.
