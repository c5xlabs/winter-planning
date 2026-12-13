# Winter Fleet rebrand decisions

## Service entry points (decision:winter-rebrand/service-names)

**Decider:** product owner and engineering

**Open.** Should `winter-hubd` and `winter-runnerd` replace `blizzard-hub` and `blizzard-runner` for both hosting and
local maintenance, or should maintenance have its own executable? This blocks final command spellings for
`product:winter-rebrand/service-runtime/service-commands` and the corresponding
`product:winter-rebrand/fleet-cutover/in-place-cutover` instructions.

## Runtime names (decision:winter-rebrand/runtime-names)

**Decider:** product owner and engineering

**Open.** Settle the public configuration names, including whether to use `winter-hub.toml`, `winter-host.toml` and
`WINTER_FLEET_*` for operator settings. This blocks the exact mapping for
`product:winter-rebrand/service-runtime/runtime-settings` and `product:winter-rebrand/fleet-cutover/upgrade-plan`.

## Python names (decision:winter-rebrand/python-names)

**Decider:** product owner and engineering

**Open.** Confirm `winter-fleet` for the Python distribution and `winter_fleet` for imports, or choose another pair that
does not claim the platform's `winter` name. This blocks the published names for
`product:winter-rebrand/python-package/build-identity` and `product:winter-rebrand/repository-migration/release-origin`.

## Companion repositories (decision:winter-rebrand/companion-names)

**Decider:** repository owners

**Open.** Choose which companion repositories move or consolidate and which retain their names, including the proposed
`winter-fleet-mock`, `winter-fleet-infra` and `winter-fleet-workspace`. This blocks the final address list for
`product:winter-rebrand/repository-migration/companion-references`, not the main Fleet destination.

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
