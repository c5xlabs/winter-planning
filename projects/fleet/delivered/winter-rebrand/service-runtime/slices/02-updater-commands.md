---
name: updater-commands
depends-on:
  - local-commands
code:
  - blizzard-infra/deploy/bin/blizzard-update::image_head
  - blizzard-infra/deploy/bin/blizzard-update::image_knows
  - blizzard-infra/deploy/bin/blizzard-update::downgrade_on_outgoing_image
---

# Select updater commands by the invoked image

Apply the updater rule of the [operation inventory](../spec.md#system) for `product:service-commands` and
`engineering:local-ownership` under `decision:winter-rebrand/service-names`.

## Change

- Select revision probes and downgrade commands by the image being invoked, through the recorded release-to-entry-point
  map that includes the previous release's original executable.
- Fail on an unknown image before any migration, and never try a second command after a failed write.
- Leave the updater's own `BLIZZARD_` settings unchanged under `decision:winter-rebrand/infra-names`.

## Acceptance

- `blizzard-infra:updater-smoke` probes and downgrades a prior and a candidate image with each one's own command, fences
  an unknown image before migration and makes no second attempt after a failed downgrade.
