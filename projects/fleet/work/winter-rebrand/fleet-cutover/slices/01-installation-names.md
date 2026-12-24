---
name: installation-names
depends-on:
  - epic:winter-rebrand/service-runtime
---

# Rename our installation's files and settings

Moves our own hub and runner hosts to the Winter file and setting names for `product:installation-names`, as the
[spec](../spec.md#rename-in-place) describes, under `decision:winter-rebrand/runtime-names` and
`decision:winter-rebrand/infra-names`. It must be done before the installation runs 0.9.

## Change

- The deployment repository ships `winter-hub.toml` and sets the hub's `WH_` names. Its own `BLIZZARD_` settings stay.
- Each runner host moves to `winter-host.toml` and `WR_` names, and each account that calls the fleet to the clients'
  Winter names.
- The operator docs name only the new files and settings.
- The hub and each host are backed up first, and compared before and after.

## Acceptance

- The deployment's files hold no old product name, and a second install run changes nothing. Verify with
  `blizzard-infra:static-contract` and `blizzard-infra:install-idempotence`.
- On the live installation, a backup exists before each rename. Afterwards the address, projects, queue, history,
  registrations and pauses are unchanged, a saved sign-in still works, and no old name is left in use. Verify with
  `blizzard-infra:prod-procedures`.
