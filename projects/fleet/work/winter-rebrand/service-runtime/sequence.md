# Name and operate the Winter services: sequence

An operator needs to recover a stopped service while agents keep using the Rust clients. Establish the local commands
and settings, put them into service together and prove the upgrade works with each supported spelling. The four slices
total **13 relative points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. local-commands** (5)

Give each maintenance operation a home, including local harness drivers and a way to check hub configuration without
starting the server. Preserve the clients' existing meanings.

- Depends on: `epic:winter-rebrand/python-package` for the distribution that owns the scripts.
- Decide first: `decision:winter-rebrand/service-names`.

**2. settings-resolution** (3)

Teach both sides of each call, including container startup and health checks, to recognize the approved settings before
writing them. Detect conflicts before a process contacts the wrong hub or opens a different store.

- Depends on: `epic:winter-rebrand/python-package` for the renamed service code.
- Decide first: `decision:winter-rebrand/runtime-names`.

**3. supervised-startup** (3)

Check the stopped stores against the recovery point and run the new commands through the installed container and host
units. Rehearse restarts in place before asking an operator to switch an installation.

- Depends on: local-commands for executable names and settings-resolution for mount and configuration selection.

**4. upgrade-evidence** (2)

Check both supported paths and publish the mapping. Leave withdrawal of old names to a later release.

- Depends on: supervised-startup for the effective commands and settings after a restart.

## Story map

```mermaid
flowchart TD
  S1["1. Local commands (5)"]
  S2["2. Settings resolution (3)"]
  S3["3. Supervised startup (3)"]
  S4["4. Upgrade evidence (2)"]
  %% Stack independent preparations in reading order.
  S1 ~~~ S2
  S1 --> S3
  S2 --> S3
  S3 --> S4
```

The command and settings changes can proceed in parallel once their names are settled.
