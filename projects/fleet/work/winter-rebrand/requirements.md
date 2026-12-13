# Winter Fleet migration requirements

For `epic:winter-rebrand`.

## Switch callers first (product:stable-agent-commands)

Operators can move live hub and runner calls to Winter one role at a time while the Blizzard services are still running.
They make that change once, under `decision:winter-rebrand/client-first`.

Acceptance:

- Before the repository moves, an operator can stage the clients on existing machines, submit a chunk and follow its
  progress through `winter hub`. A worker uses `winter runner` to read its assignment, stage an artifact and report
  session exit.
- New assignments, worker hooks, workspace instructions and automation use the Winter commands for those operations.
  Before retiring an old command, the operator can identify queued or paused work that still calls it and let that work
  finish or reissue it with updated instructions.
- The same workflow runs after the rename without edits to command lines or result parsers. It reaches the intended hub
  and project with the operator's saved session, and workers retain only the authority of their own leases.

## Operate the services by their Winter names (product:service-commands)

An operator can install and maintain each service alongside its Rust client. The service entry points are distinct from
`winter-hub` and `winter-runner` under `decision:winter-rebrand/service-names`.

Acceptance:

- An operator can initialize, start and stop either service without invoking `blizzard`. Store migrations and offline
  recovery still work with the service stopped.
- The hub container and runner host service definitions start the intended daemons after a restart. Running a client
  with no arguments still shows help; `winter runner start` still releases a pause on a running host.

## Install and use Winter Fleet (product:fleet-identity)

An operator starting from a Winter Fleet release can install the right components and follow the guidance through to the
running fleet without translating Blizzard names.

Acceptance:

- The repository, release assets, Python distribution and hub image identify Winter Fleet. Installation instructions and
  deployment pins point to the matching artifacts.
- On the first release from `c5xlabs/winter-fleet`, operators install each client with `winter install <role> <version>`
  without an override. Both clients report that release's version.
- Operators can still check previously verifiable Blizzard releases against the publisher that signed them, including
  releases from before the Rust clients shipped. Tags before `v0.2.0-rc.2` remain outside the verification window.
- After the repository moves, the fleet can pick up a new issue from the renamed repository without importing previously
  ingested issues a second time.
- The hub and runner web interfaces, help, diagnostics and worker instructions use the same product and role names.
- From a participating workspace an agent can reach the installed guidance offline and follow its examples using only
  Winter commands, under `decision:winter-rebrand/context-entry`.

## Move the existing fleet once (product:in-place-cutover)

An operator can pause new starts, drain active work and move the hub and runner hosts together. A short outage is
acceptable under `decision:winter-rebrand/compatibility`.

Acceptance:

- Before stopping services, the operator can see which settings, environment variables, paths and service definitions
  need changes, what to back up and which builds to keep for recovery.
- After restart the operator sees the same registered runners, projects, pending work, history and artifacts. A runner
  can take a queued chunk without re-enrolment, duplicate execution or a fresh store.
- Before reopening the queue, the operator can verify the target fleet and runner identities or restore the prior
  builds, configuration and saved state if those checks fail.
