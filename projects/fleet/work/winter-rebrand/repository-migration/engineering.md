# Repository migration engineering requirements

For `epic:winter-rebrand/repository-migration`.

## Rebind rather than reingest (engineering:forge-continuity)

For `product:repository-continuity`, reconcile the identity seen by the forge with the fleet's stored source, repository
and work-item identities before permitting writes at the new address.

Acceptance:

- A rehearsal covers the old and new slugs, an existing issue and pull request, a new issue and a second reconciliation.
  The same logical records and links survive both runs.
- Missing, conflicting or unauthorized mappings stop the affected operation. No redirect carries a credential or
  substitutes for a verified destination.
- Require Blizzard to be down under `decision:winter-rebrand/down-for-moves`, with no unfinished work tied to old
  delivery coordinates, before transfer. Preserve historical origin and merge evidence unchanged.

## Verify release origin (engineering:artifact-provenance)

For `product:release-origin`, verify client archives, checksums, wheel, image and deployment references against the same
immutable build under `decision:platform/component-install/release-source`.

Acceptance:

- Before transfer, require a public `epic:fleet-cli-release` cut that passed
  `engineering:fleet-cli-release/client-installation`, and no candidate awaiting promotion. Verify historical assets
  against the publisher identified by the tagged tree, independently of the download address.
- Rehearse with staged artifacts before transfer. At publication verify every asset's provenance under
  `decision:release-policy-baseline`, both official role installs, wheel version, image digest, signing workflow and
  source revision. Reject incomplete or mixed sets before pinning.
- Verify prior artifacts remain recoverable independently of redirects. Never retag a released version or use a floating
  image as rollback input.

## Account for dependent owners (engineering:reference-inventory)

For `product:companion-references`, classify references by owner and by whether automation can change them under
`decision:winter-rebrand/companion-names`.

Acceptance:

- Cover clone URLs, extensions, automation, workflow permissions, package registries and work sources in the mapping.
  Separate changes to versioned files from account transfers and operator-owned configuration.
- Check clean and existing environments without redirect assistance. A repeat leaves no duplicate checkout, silently
  changed upstream or lost working change.
- Match each host's effective workspace records to its bootstrap definitions and clone origins. Prove a new acquisition
  works before resuming starts, preserving held worktrees and subscriptions.
- Preserve `product:governed-context`: the application entry point still reaches its canonical conventions, architecture
  and verification guidance. Retire a context source only after its consumers move.
