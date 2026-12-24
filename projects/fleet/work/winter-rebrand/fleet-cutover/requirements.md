# Winter names on our own installation

For `epic:winter-rebrand/fleet-cutover`.

## Rename the settings before the old names go (product:installation-names)

Before the installation runs 0.9, the operator renames its configuration files and settings to the names of
`decision:winter-rebrand/runtime-names`, and finds the same fleet afterwards.

Acceptance:

- The hub reads `winter-hub.toml`, each runner host reads `winter-host.toml`, and the hub, the hosts and the commands
  that call them take their settings from `WH_` and `WR_` names. No old name is left for 0.9 to ignore.
- The deployment's own `BLIZZARD_` settings stay, under `decision:winter-rebrand/infra-names`.
- A backup taken before the rename can restore the hub and each host.
- Afterwards the hub has the same address, projects, queue and history. The same hosts and runners are registered, a
  paused runner is still paused, and nobody has to sign in again.
