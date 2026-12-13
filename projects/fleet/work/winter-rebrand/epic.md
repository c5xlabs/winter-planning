---
epic: winter-rebrand
refinement: outline
status: planned
---

# Rebrand Blizzard as Winter Fleet

A standalone epic for `milestone:winter-migration`. Product requirements live in [requirements.md](./requirements.md).

## The problem

An operator can submit work with `winter hub` today and still send a worker instructions to run `blizzard runner`. Those
instructions can sit in a queued assignment longer than the old executable stays on the host. Renaming the Python
package and services at the same time as the commands would leave the operator hunting for broken calls while trying to
bring the fleet back up.

## The outcome

Operators and agents switch to the Rust clients against the running Blizzard services first. Once a worker can finish an
assignment that way, the operator can move the existing installation to Winter Fleet in one planned maintenance window.
The same commands reach the same work afterwards. Only people installing or maintaining the services need to know what
changed on the hosts.

Winter Fleet is the hub and its runners, available through `winter hub` and `winter runner` independently of Winter
Workspace. Its code and releases move together from `paul-gross/blizzard` to `c5xlabs/winter-fleet` under
`decision:platform/component-install/release-source`.

## Left for later

- `initiative:go-hub-daemon` and `initiative:go-runner-daemon` own replacing the Python services. Neither rewrite is
  needed to give the services their Winter names.

## What this epic is not

- A new distribution channel. `epic:fleet-cli-release` owns publishing the clients and `epic:platform/component-install`
  owns fetching them.
- A `winter fleet` command group or a requirement to install Workspace to operate Fleet.
- A permanent second set of Blizzard commands, packages or configuration names.
- Rewriting historical records or changing a working protocol solely to remove the word `blizzard`.

## Depends on

- `epic:fleet-cli-parity` for the live operations that agents can move to Winter before the rename.
- `epic:fleet-cli-release` for a verified public Blizzard release with both clients installed through Winter. Before
  moving the repository, confirm every outstanding candidate has been promoted or explicitly set aside.
- `epic:cli-context` for the guidance agents use from either Rust client before and after cutover.
