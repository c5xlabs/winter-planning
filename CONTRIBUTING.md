# Contributing

## Read first

- [README.md](./README.md): adding or changing a document, for where it goes, its frontmatter, and its ids

## Delivery

- **Landing**: pull request. Everyone opens one, maintainers and the fleet included, so the format checks run before a
  change lands.
- **History**: maintainers land pull requests rebased, so each commit stays a readable step in the plan; the fleet's
  land as merge commits. GitHub does not protect `master`.
- **Required checks**: none enforced by GitHub. `dprint + rumdl` runs on every pull request and again on `master`. Wait
  for it before merging. No approval is required.

## Commit messages

Conventional Commits. The scope is the epic or initiative id, such as `fleet/adopt-di`, or the project for a
project-wide change, such as `fleet`; a change to the whole repository has none. `feat` adds an epic or initiative, or a
new requirements, spec, or slice file; `chore` moves a status or archives delivered work; `docs` is any other edit.

## Checks

A change passes the two checks CI runs before it lands, from the repository root. `./scripts/check-build.sh` runs both
and prints the command that fixes each failure.

```sh
npx --yes dprint@0.55.2 check   # dprint fmt applies the format
uvx rumdl@0.2.54 check .        # rumdl check . --fix applies what it can
```
