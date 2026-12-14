---
epic: winter-rebrand/repository-migration
refinement: outline
status: planned
---

# Move the repository and distribution to Winter Fleet

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

The Winter installer looks for Fleet releases in a repository that does not yet publish them. The fleet also builds
itself. Moving the repository without updating its work sources could make an old issue look new or send a delivery to
the wrong place.

## The outcome

Contributors find the existing project, issues and history at `c5xlabs/winter-fleet`. Operators can obtain the
corresponding services and clients there, and can still verify and retrieve the builds released before the move.
Existing project links still identify the same work. Maintainers can repoint existing checkouts of the companion
repositories, such as infrastructure and developer context, to their new addresses.

## Depends on

- `epic:winter-rebrand/client-adoption` for the writer hold that keeps the hub from writing during transfer.
- `epic:winter-rebrand/product-identity` for the release's user-facing name and guidance.
- `epic:winter-rebrand/python-package` for the renamed distribution the release publishes.
- `epic:winter-rebrand/service-runtime` for installable services and their upgrade instructions.
- `epic:fleet-cli-release` for a verified public Blizzard release with both clients installed through Winter.
- `epic:platform/component-install` for independent installs without overrides from the first release at the
  destination.
