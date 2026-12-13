---
epic: fleet-cli-release
refinement: outline
status: planned
---

# Release the Rust Hub and Runner clients

Supports `initiative:rust-hub-cli` and `initiative:rust-runner-cli`, whose clients `epic:fleet-cli-parity` proved
against the running daemons. `epic:platform/component-install` fetches these releases once they are published.

## The problem

`winter hub` and `winter runner` are proven only on the machine that built them. An operator or a runner host that wants
the native clients has to build them from a Blizzard checkout, and nothing shows that the same binary runs on the Linux
and macOS machines the fleet actually uses. Until a release exists, `winter install hub` and `winter install runner`
have nothing to fetch, and switching a role from the Python client stays a by-hand build.

## The outcome

Every Blizzard release publishes the Hub and Runner clients as separate components for static musl Linux and the minimum
supported macOS, each on x86_64 and aarch64, under the shared CLI runtime baseline. Each packaged role has been run on
all four baselines before the release goes out. An operator fetches the role they want with `winter install` and uses it
through the normal `winter <role>` entry point, with no Python and no checkout.

## What this epic is not

- Rewriting either daemon; the clients keep talking to the existing Hub and Runner over HTTP.
- Changing which client a launcher selects by default, or retiring the Python commands.
- Fetching and caching releases on the client, which `epic:platform/component-install` owns.
