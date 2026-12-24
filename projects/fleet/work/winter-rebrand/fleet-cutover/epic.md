---
epic: winter-rebrand/fleet-cutover
refinement: final
status: in-progress
---

# Run our own installation under its Winter names

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

Our own installation runs Winter Fleet, but its configuration files and settings still carry the Blizzard names. 0.9
stops reading them, so an installation that reached it unchanged could start without its settings or credentials.

## The outcome

The switch itself is done: the hub and runners run as `winter-fleet`, moved by ordinary deploys under
`decision:winter-rebrand/down-for-moves`, with their jobs, history and sign-ins kept. What remains is to rename the
configuration files and settings before the installation runs 0.9. The operator then upgrades to it like any other
release.

## Depends on

- `epic:winter-rebrand/service-runtime` for the Winter names and the releases that read both.
