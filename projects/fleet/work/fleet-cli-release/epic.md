---
epic: fleet-cli-release
refinement: final
status: in-progress
external: github:paul-gross/blizzard#2872
---

# Publish the Rust Hub and Runner clients with every Fleet release

Supports `initiative:rust-hub-cli` and `initiative:rust-runner-cli` for `milestone:winter-migration`. Product
requirements live in [requirements.md](./requirements.md).

## The problem

An operator can deploy a published Blizzard release but has to build the Rust clients from a checkout.
`epic:fleet-cli-parity` proved the clients against the running services, but an operator still has to choose a source
revision and find out whether the resulting binary runs on each machine.

## The outcome

An operator uses the Fleet release version to install just the Hub client on a laptop or just the Runner client on a
worker host. Both ship alongside the services under `decision:fleet-cli-release/release-unit`. Installing a client
requires neither a Python environment nor a checkout, and the operator can switch clients without redeploying the fleet.

## Left for later

- `epic:winter-rebrand/repository-migration` moves the repository and its releases to `c5xlabs/winter-fleet` after a
  verified public Blizzard cut and proves the first live installs without overrides.
  `epic:winter-rebrand/service-runtime` owns the Python command transition.
- `initiative:go-hub-daemon` and `initiative:go-runner-daemon` own replacing the services the clients talk to.

## Depends on

- `epic:fleet-cli-parity` supplies the two clients and their checks against the running services.
- `epic:platform/release-automation` establishes the package layout and supported systems.
- `epic:platform/component-install` supplies exact installs and rehearsals. Before the native install proof, Platform
  maintainers must also publish a compatible `winter` release for all four targets.
