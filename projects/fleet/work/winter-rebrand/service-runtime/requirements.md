# Service commands and runtime settings

For `epic:winter-rebrand/service-runtime`.

## Keep local maintenance available (product:service-commands)

An operator manages each daemon as `winter-fleet hub` or `winter-fleet runner`, distinct from the `winter hub` and
`winter runner` clients. `decision:winter-rebrand/service-names` governs the local commands.

Acceptance:

- A host operator can initialize, start, stop and restart the intended service. Store migrations, offline recovery and
  local configuration checks work with that daemon stopped and without invoking `blizzard`. Checks that need a
  connection to the hub say so before the operator begins.
- Installation and upgrade guidance maps each previous local operation, including harness driver and maintenance
  commands, to a runnable replacement or an explicit reason it is unavailable.
- The hub container and host supervisor start the intended daemon after a restart. A bare client prints help;
  `winter runner start` only releases a pause. Neither client launches a daemon when a connection fails.

## Carry settings and access forward (product:runtime-settings)

Operators can map existing configuration and environment settings to their new names without guessing which value will
win. Public names follow `decision:winter-rebrand/runtime-names`.

Acceptance:

- A fresh install documents the Winter settings. An upgrading operator can distinguish settings to rename from values
  and directories to keep, including credentials, service locations and overrides.
- Conflicting old and new values give an actionable diagnostic before the wrong service or store is used. No credential
  appears in that diagnostic.
- Existing operator sessions can still reach the same hub. A registered host retains its runners, and workers can
  authenticate and report evidence with their existing role and scope.

## Follow traces across the rename (product:trace-names)

An operator reading Fleet's traces finds the same spans under Winter names after the upgrade, which renames them in one
break under `decision:winter-rebrand/trace-break`.

Acceptance:

- The upgrade note maps each previous trace service and attribute name to its replacement, so the operator can update
  saved queries, boards and triggers.
- After the upgrade, a span carries Winter names only, never both spellings.

## Know when an old name can go (product:retirement-guidance)

Under `decision:winter-rebrand/compatibility`, an operator can tell what is deprecated and when a separate release may
withdraw it.

Acceptance:

- Upgrade notes pair each affected supported spelling with a replacement and its availability. Existing scripts do not
  receive migration prose on their data stream.
- An operator can confirm the new installation runs without relying on a deprecated command or setting before removing
  the old installation.
