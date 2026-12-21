# Fleet CLI release decisions

## Patch candidates (decision:fleet-cli-release/patch-candidates)

**Decider:** engineering

Apply `decision:release-policy-baseline` to every stable version on lines carrying the clients. A critical patch gets
its own verified candidate without waiting for the next minor train; unconverted lines retain their direct patch
procedure under `decision:shared-release-capability`.

## Inventory cutover (decision:fleet-cli-release/inventory-cutover)

**Decider:** engineering

Land the verifier before switching publication, then add a tracked launcher pin file in the same change that first
requires both clients. The tagged tree identifies the inventory even on an older maintenance branch, where version order
alone cannot tell whether the branch contains the change.

## Native packaging (decision:fleet-cli-release/native-packaging)

**Decider:** engineering

Use locked Cargo builds and a Fleet-owned packager for the shared Winter archive layout. This keeps the two role
manifests distinct and lets Blizzard's publisher consume the checked files without a second release workflow.

## Release unit (decision:fleet-cli-release/release-unit)

**Decider:** product owner

Keep Fleet as one release unit under `decision:release-versioning`: both Rust clients, the services and the bundled web
application share Blizzard's existing version history, tags and release notes. An operator can identify the combination
tested together by one version while installing either client separately under
`decision:platform/component-install/release-source`.

## Publication (decision:fleet-cli-release/publication)

**Decider:** product owner and engineering

Extend Blizzard's existing tag workflow to publish the Rust packages alongside the wheel and image. One publisher can
check the complete inventory before creating the immutable GitHub Release, without two workflows racing for the same
tag.

## Candidate promotion (decision:fleet-cli-release/promotion)

**Decider:** product owner and engineering

Keep Blizzard's line-opening candidate bake and same-commit promotion. Stamp the Rust packages from the full tag version
at build time so promotion changes the reported version without introducing a new source commit or a separate CLI
release cut.
