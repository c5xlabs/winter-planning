---
name: document-version-management
external: github:c5xlabs/winter#104
depends-on:
  - current-command
  - prove-version-races
---

# Document version management and exercise the complete workflow

Complete the contributor guidance in [Ownership](../spec.md#ownership) and the terminal exercise for
`product:first-run-install` and `product:offline-components`. Follow `engineering:version-fixtures` and
[Compatibility and rollout](../spec.md#compatibility-and-rollout) so a checkout exercise never reaches live releases.

## Change

- Complete the route and change guides in `context/architecture/{structure,changes}.md` and
  `context/tooling/development.md`. Identify who reads, installs, edits, retires and hands off, and where to change
  catalog, configuration and cache rules.
- Map command, adapter, interruption and legacy regression subjects to their focused checks in
  `context/standards/testing.md`. Extend the `winter:manual` scope and production exercise in
  `context/verification/{matrix,exercises}.md`.
- Walk through installation without selection, first online use, offline reuse, inspection, one-off execution, checking
  and applying an update, switching back and protected removal in a disposable tree.
- Update the installer's rehearsal exercise under
  [Repository and cache binding](../spec.md#repository-and-cache-binding). Use the original base for the explicit fork
  install, then the reported home for an offline one-off run. Explain why a repository override alone cannot redirect
  discovery or automatic downloads.

## Acceptance

- Following the terminal exercise with loopback releases yields the documented selections, executable path, command
  output and offline refusals. No real component, user configuration or remote release is needed: `winter:manual`.
- Identically versioned official and fork recorders are distinguishable. The offline trial runs the fork without
  changing defaults, and a missing rehearsal entry fails without fetching the official build: `winter:manual`.
- A reader can follow the guidance to each owner, applicable test tier and exercise; every route and citation resolves:
  `winter:manual-context-references`.
- Documentation formatting, lint and both launcher configurations pass: `winter:check`.
