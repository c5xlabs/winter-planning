# Winter Fleet rebrand decisions

## Manual live activation (decision:winter-rebrand/manual-activation)

**Decider:** product owner

The fleet operator carries out the live switch to the Rust clients by hand, deciding each step at the time rather than
following a scripted or tested procedure. It runs once on one installation, so codifying it would cost more than the
judgment it replaces.

## Blizzard is down for the moves (decision:winter-rebrand/down-for-moves)

**Decider:** product owner

Blizzard is down while the repository transfers and while the installation is cut over. Pausing the runners does not
stop the hub, which still starts scheduled work and delivers to the forge, so beforehand the operator also turns off the
schedules and lets open deliveries finish. The hub then has nothing of its own to do when it first starts again, with
the runners still paused, and the operator checks it before turning anything back on.

A switch that keeps the hub up but idle was considered. It would be used once or twice on one installation, so building
and proving it would cost more than the downtime.

## Hub image name (decision:winter-rebrand/hub-image)

**Decider:** product owner

Releases from `c5xlabs/winter-fleet` publish the hub image as `ghcr.io/c5xlabs/winter-fleet-hub`. It keeps the
`{owner}/{repo}-hub` pattern, so a verifier derives the image from the recorded publisher for old and new tags alike.

## Deployment repository names (decision:winter-rebrand/infra-names)

**Decider:** product owner

`blizzard-infra` keeps its own `BLIZZARD_` installer and updater settings, because they configure the Blizzard
installation under `decision:winter-rebrand/instance-name`; only the values it passes to the released product use that
product's `WH_` and `WR_` names.

## Rename traces in one break (decision:winter-rebrand/trace-break)

**Decider:** product owner

Trace names change outright in one breaking trace-schema raise, in the release that removes the old command names and
settings: service names and `winter.fleet.*` attributes replace the Blizzard ones with no release recording both. A span
carries one service name, so the break is unavoidable, and doubling every attribute or span to soften it would cost
every trace for a transition the upgrade note already covers.

## Blizzard as an instance name (decision:winter-rebrand/instance-name)

**Decider:** product owner

After the rebrand, Blizzard stops naming the product and names our own Winter Fleet installation, the one that develops
the Winter products; its hub stays at `https://blizzard.grosscode.net`. Keeping the address leaves every operator
session, runner registration, sign-in callback and saved link pointing at the same hub, and "Blizzard" from then on
means that deployed hub, not the software it runs.

## Service entry points (decision:winter-rebrand/service-names)

**Decider:** product owner and engineering

`winter-fleet` replaces `blizzard` as the one executable that hosts the Python daemons and carries their local
maintenance, as `winter-fleet hub` and `winter-fleet runner`. `blizzard-hub` and `blizzard-runner` get no replacement of
their own: each only repeats a `blizzard` subcommand. The names `winter-hubd` and `winter-runnerd` stay free for
`initiative:go-hub-daemon` and `initiative:go-runner-daemon`.

## Runtime names (decision:winter-rebrand/runtime-names)

**Decider:** product owner and engineering

Each role takes one environment prefix, `WH_` for the hub and `WR_` for the runner, replacing both `BZ_` and
`BLIZZARD_`; a setting both roles read gets a variant under each prefix, `X-Blizzard-*` headers become `X-Winter-*`,
`blizzard.*` trace attributes become `winter.fleet.*`, and Blizzard filenames become Winter ones, `winter-hub.toml`,
`winter-host.toml` and `winter/fleet/sessions.json`. `WINTER_` stays with the `winter` launcher and `WW_` with
Workspace, so a prefix always names the component that reads it; the deployment's Compose project name stays, because it
selects the existing volumes.

## Python names (decision:winter-rebrand/python-names)

**Decider:** product owner and engineering

The Python distribution is `winter-fleet` and its import package `winter_fleet`. The pair matches the
`c5xlabs/winter-fleet` repository and the suite's `winter-<product>` naming without claiming the platform's `winter`.

## Companion repositories (decision:winter-rebrand/companion-names)

**Decider:** repository owners

Every companion moves under the product's name and none consolidates: `blizzard-mock` → `winter-fleet-mock`,
`blizzard-context` → `winter-fleet-context`, `blizzard-usage` → `winter-fleet-usage` and `blizzard-workspace` →
`winter-fleet-workspace`. One `winter-fleet-` prefix keeps the companions beside the repository they serve.

`paul-gross/blizzard-infra` is not a companion. It holds one operator's private deployment rather than part of the
product, so it keeps its owner, name and visibility.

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

Use one documented upgrade and restore procedure because the operator can coordinate the hub and all runner hosts, and
deprecate released names under the existing release policy and leave breaking removals to a separately authorized
release rather than maintaining parallel interfaces indefinitely. 0.7 renames the package, and `blizzard`,
`blizzard-hub` and `blizzard-runner` keep working with a notice; the same release adds the Winter settings, files and
headers beside the old ones. 0.9 removes the three old names, the Python live clients, which never get a `winter-fleet`
spelling, and the old settings, files and headers together, and changes trace names under
`decision:winter-rebrand/trace-break`. Operators then meet one breaking release rather than two, and every old setting
has a minor with both names first.

## Leave store verification out of the rename (decision:winter-rebrand/no-store-check)

The rename does not add a check that an upgrade starts against the store it stopped. Starting on a wrong or empty volume
is a risk the rename neither causes nor widens, the updater already copies the stopped store before every upgrade, and a
fingerprint, inventory and lock subsystem is more than that rare mistake is worth. The image and the packaged units
start the new commands without it.
