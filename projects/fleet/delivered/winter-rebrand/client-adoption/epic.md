---
epic: winter-rebrand/client-adoption
refinement: final
status: delivered
external: github:paul-gross/blizzard#2948
---

# Switch agents and operators to the Rust clients

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

A worker follows the command in its assignment, but its harness also runs commands on its behalf. Updating the prompt
alone can leave a worker able to publish an artifact but unable to signal that its session ended.

## The outcome

An operator switches one role at a time on existing hosts. A worker can ask a question, resume and finish through the
installed Winter tools while the original Python services run. Once the fleet's own callers have switched, the Python
client commands announce their deprecation and name the Winter command replacing each.

## Left for later

Listing the assignments that still use older commands, which `epic:feature-removal/python-clients` checks before it
removes them. Blizzard is down for the moves under `decision:winter-rebrand/down-for-moves`, so nothing here holds the
hub.

Starting daemons, migrating stores or replacing host-local drivers. Those calls belong to
`epic:winter-rebrand/service-runtime`.

## Depends on

- `epic:fleet-cli-parity` for the live client behavior and authority boundaries.
- `epic:cli-context` for offline guidance on a host with only one role installed.
- `epic:fleet-cli-release` for staged archives where the native compiler and launcher target triples differ.
