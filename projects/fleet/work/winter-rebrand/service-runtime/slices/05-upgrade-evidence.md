---
name: upgrade-evidence
depends-on:
  - local-commands
  - settings-resolution
  - worker-identity
---

# Publish the supported upgrade mapping

Complete the [release evidence](../spec.md#data) for `product:retirement-guidance` and `engineering:retirement-evidence`
under `decision:winter-rebrand/compatibility`.

## Change

- Reconcile each released spelling with the effective scripts, settings and driver paths. Document availability,
  deprecation, upgrade instructions and removal conditions in the release notes and host guides.
- Extend `blizzard:rehearsal` with separate legacy and replacement-only candidate installations. Strip deprecated
  executables, files and environment aliases from the latter. Keep data streams free of migration messages.

## Acceptance

- `blizzard:change-notes`, `blizzard:docs-references` and `blizzard:compat` cover every affected supported name without
  removal or broad exceptions.
- `blizzard:rehearsal` compares effective executable and settings sources through restart and driver invocation,
  including environment aliases outside the compatibility export. Both legs must reach the same original work.
- `blizzard:image-smoke` and `blizzard:gate`'s unit guard show the image and the packaged units start and migrate
  through `winter-fleet` commands, and the image starts the same store again after a restart.
