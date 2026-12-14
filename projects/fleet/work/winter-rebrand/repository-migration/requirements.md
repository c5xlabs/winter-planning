# Repository and distribution migration

For `epic:winter-rebrand/repository-migration`.

## Keep one project history (product:repository-continuity)

Contributors can resume work at `c5xlabs/winter-fleet` after the transfer from `paul-gross/blizzard` under
`decision:platform/component-install/release-source`.

Acceptance:

- Contributors can clone, fetch and propose a change at the new address. Existing commit and tag identities, issues and
  pull requests remain discoverable, including work open at transfer.
- An operator can update the fleet's source and repository links without creating a new project. Rechecking an ingested
  issue does not duplicate it; a new issue is ingested once.
- Delivery checks, links and write operations resolve to the intended repository. A missing permission is visible before
  the operator resumes automated delivery.

## Obtain a matched release (product:release-origin)

Operators can select a Winter Fleet release and obtain the right client, Python wheel and hub image for that build.
`decision:winter-rebrand/python-names` governs the Python artifact and `decision:winter-rebrand/hub-image` the image.

Acceptance:

- The official release has separate hub and runner client downloads under one version. Each can be installed through
  `winter install <role> <version>` without the other role, Workspace or a source checkout. On the first release from
  `c5xlabs/winter-fleet` both installs work without overrides and report that release's version.
- Operators can still retrieve releases published before the transfer and verify them against their original publisher,
  including releases before the Rust clients shipped. Tags before `v0.2.0-rc.2` remain outside the verification window.
- Installation guidance, image references and deployment pins resolve to the declared build. Operators can verify what
  they obtained and retrieve the prior pinned build for recovery.
- A missing, incomplete or mismatched release cannot silently select a newer version or replace a working pin.

## Keep dependent checkouts usable (product:companion-references)

Maintainers can update existing checkouts and create a working environment from the published repository list.
`decision:winter-rebrand/companion-names` governs each companion's destination.

Acceptance:

- The address list covers infrastructure, mock tooling, developer context, usage guidance and the development workspace.
  It identifies what moves, what stays and which owner must act.
- A fresh environment resolves the intended repositories and guidance. An existing one can update remotes without
  discarding local changes, branches or worktrees.
- The operator can identify any remaining reference that relies on a redirect or on access granted only to the previous
  owner before retiring it.
