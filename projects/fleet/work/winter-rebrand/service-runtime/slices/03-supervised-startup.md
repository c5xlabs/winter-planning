---
name: supervised-startup
depends-on:
  - local-commands
  - settings-resolution
---

# Start the renamed services against the intended roots

Apply [supervisor ownership](../spec.md#system) and [boot rules](../spec.md#flows) for `product:service-commands`,
`product:runtime-settings`, `engineering:local-ownership` and `engineering:runtime-contracts` under
`engineering:identity-boundary`.

## Change

- Update the image entry point, Compose examples, units, drop-ins and pre-start commands in place. Distinguish fresh
  initialization, upgrade and an explicit maintenance invocation.
- Exercise migration and startup on copies of existing roots. Keep one process per service instance.
- Require an external store inventory for managed upgrades. Verify it read-only before migration and start with explicit
  service commands against the same mounts instead of triggering fresh initialization.
- Extend `tests/guards/test_systemd_units.py` and add `blizzard:unit-restart` on a disposable systemd host with
  installed units and drop-ins. Bind migration to the stopped-store fingerprints taken under the writer fence.

## Acceptance

- `blizzard:image-smoke` and `blizzard:compose-smoke` check fresh and existing mounts, refuse a missing upgrade mount
  and preserve explicit command behavior. Extend both with a valid config bound over a replacement empty volume: the
  upgrade refuses it without creating a database. Reject a different store and an older copy at the same path with
  identical ids and schema before migration. Accept the sealed original.
- `blizzard:gate` checks packaged units. `blizzard:unit-restart` rejects stale absolute paths and conflicting drop-ins,
  proves migration failure prevents launch and verifies the effective commands and one owner after restart.
- `blizzard:service-test-scoped` checks stop, offline recovery and restart with the original host registration and no
  legacy executable on the search path.
