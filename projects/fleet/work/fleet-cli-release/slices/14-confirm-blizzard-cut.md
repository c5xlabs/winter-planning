---
name: confirm-blizzard-cut
external: github:paul-gross/blizzard#2886
depends-on:
  - publish-with-fleet
---

# Confirm a public Blizzard cut before the repository moves

At a maintainer-approved cut, collect the [operator handoff](../spec.md#operator-handoff) for
`product:published-clients`, `product:install-either-client`, `engineering:combined-inventory` and
`engineering:client-installation` under `decision:fleet-cli-release/release-unit`.

## Change

- Record the first successful public Blizzard cut and its evidence with the delivery record. The maintainer alone signs
  and pushes release tags. A green pull request or a loopback install is insufficient.
- Confirm no promotion is pending. Record a successful promotion or the maintainer's decision to set aside each
  outstanding candidate before declaring the repository ready to move.
- On failure apply [recovery](../spec.md#failure-and-recovery) and withhold transfer until a superseding cut passes.
  Leave the first live official-source run to `epic:winter-rebrand/repository-migration`.

## Acceptance

- `blizzard:ci` and `blizzard:manual-release-verify`: the complete run succeeds and independent verification confirms
  each published pair, the existing Python artifacts, signed image and attestations.
- `fleet-cli:release-evidence`: all eight role/target results match that public release and use the reported rehearsal
  homes. Neither role requires the other, a Python installation or a source checkout.
- `fleet-cli:release-evidence`: the operator confirms the recorded dispositions leave no open promotion on any line.
