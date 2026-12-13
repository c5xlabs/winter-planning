# Winter Fleet rebrand decisions

## Service entry points (decision:winter-rebrand/service-names)

**Decider:** product owner and engineering

**Open.** Should `winter-hubd` and `winter-runnerd` replace the Python `blizzard-hub` and `blizzard-runner` entry
points, including their local maintenance commands, or should those commands have a separate home? This blocks the
installation and upgrade instructions for `product:service-commands`.

## Installed guidance (decision:winter-rebrand/context-entry)

**Decider:** product owner

Ship `winter hub context` and `winter runner context` directly in the Rust clients under `epic:cli-context`. An agent
can follow the workspace's instructions with either role installed, without a Python command to migrate at cutover.

## Switch clients before renaming Python (decision:winter-rebrand/client-first)

Move live callers to the Rust clients before renaming the Python distribution, source directories, imports and service
entry points so the package move cannot strand agents on the old executable. Keep the worker environment and saved
session location usable across that boundary: the Rust clients themselves read `BLIZZARD_RUNNER_URL`,
`BLIZZARD_LEASE_TOKEN` and the `blizzard` session directory.

## One coordinated upgrade (decision:winter-rebrand/compatibility)

Use one documented upgrade and restore procedure because the operator can coordinate the hub and all runner hosts.
Deprecate released names under the existing release policy and leave breaking removals to a separately authorized
release rather than maintaining parallel interfaces indefinitely.
