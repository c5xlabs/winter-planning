---
epic: component-install
refinement: final
status: in-progress
external: github:c5xlabs/winter#63
---

# Winter component install

A standalone capability epic supporting `epic:workspace/rust-adoption/workspace-release`: a person obtains the release a
selection names without assembling the version cache by hand. Hub and runner releases are fetched the same way once
Fleet plans and publishes them. Its product requirements live in [requirements.md](./requirements.md).

## The problem

The `winter` command runs only component versions already in the shared version cache, and nothing puts them there. A
person whose workspace pins a Workspace release, or who wants a newer hub or runner, has no supported way to obtain that
release; they are told it is missing and left to assemble the cache by hand.

## The outcome

A person can ask `winter` to fetch a published Workspace, hub, or runner release for their machine, or every release
their current selections need, and then use it through the normal entry point. A fetched release is checked before it
becomes usable, a failed fetch leaves nothing half-installed, and fetching never changes which version a workspace or
role selects. Running a command stays offline and predictable: an uncached version is still reported, now with the
command that would fetch it.

A maintainer can rehearse an exact Workspace, hub or runner release from a public GitHub fork. Each role can use its own
fork, and the installer keeps fork builds separate from official releases of the same version.

## What this epic is not

- Setting a workspace pin or a role's default version by command; selections stay hand-edited, and no epic plans that
  command yet.
- Removing cached releases that no selection uses; a person deletes an entry by hand, and no epic plans a cleanup
  command yet.
- Publishing releases or defining their packaging; `epic:release-automation` and each product's release work own that.
- Fetching a missing version automatically when a command runs.
- Updating the `winter` executable itself, which Homebrew installs.
- Making a component installed by a Homebrew formula reachable through `winter <role>`; how product formulas relate to
  the version cache is `decision:homebrew-components`.
- Building a component from source.
- Checking a release's build attestations; a fetch trusts the published checksum under
  `decision:component-install/release-source`.

## Depends on

- `epic:launcher-shim`, for the version cache layout and the selections fetching reads.
- `epic:release-automation`, for published releases to fetch.
