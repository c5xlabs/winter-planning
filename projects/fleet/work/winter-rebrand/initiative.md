---
initiative: winter-rebrand
refinement: final
epics:
  - client-adoption
  - product-identity
  - python-package
  - service-runtime
  - repository-migration
  - fleet-cutover
  - trace-names
---

# Rebrand Blizzard as Winter Fleet

Operators bring their existing hub and runners into Winter without asking agents to learn a second set of commands.

## The problem

An operator submits a chunk with `winter hub`. Hours later a worker opens instructions that still say `blizzard runner`.
If the executable has disappeared in the meantime, the worker cannot even ask for help through its lease. The same name
also identifies the software the operator installs and, in places, the data it opens. Changing the wrong name can make a
working fleet look empty.

The [rename inventory](./research/rename-scope/inventory.md) distinguishes the mechanical import change from the smaller
set of places where an old name can still select a command, credential or store.

## The outcome

With `epic:winter-rebrand/client-adoption`, people and agents can finish real work through Winter while the original
services still run. `epic:winter-rebrand/product-identity` makes the board and guidance describe those same tools.
`epic:winter-rebrand/python-package` gives maintainers a Winter build and operators the `winter-fleet` command, and
`epic:winter-rebrand/service-runtime` gives the services' settings their Winter names. `epic:winter-rebrand/trace-names`
renames the traces later, in the release that removes the old names.

Contributors and operators find the project and its releases at one new address through
`epic:winter-rebrand/repository-migration`. With `epic:winter-rebrand/fleet-cutover` the operator can move an
installation in one maintenance window, verify it before admitting work and recover if a check fails. The
[sequence](./sequence.md) explains which changes can land independently.

## Left for later

`initiative:go-hub-daemon` and `initiative:go-runner-daemon` own replacing the Python services. Neither is required to
operate Winter Fleet.

## Stance

- Winter Fleet is an independently installable Winter product. Its roles are `winter hub` and `winter runner`; neither a
  `winter fleet` subcommand of the launcher nor a Winter Workspace installation is required. `winter-fleet` runs and
  maintains the services under `decision:winter-rebrand/service-names`.
- Switch live callers first under `decision:winter-rebrand/client-first`. The installed guidance belongs to
  `epic:cli-context`. `epic:fleet-cli-release` proves both Rust clients in a public Blizzard release before transfer.
- Preserve existing work and authority. Use `decision:winter-rebrand/compatibility` for released names. A historical
  record, customer identifier or working protocol need not change spelling to count as migrated, and our own
  installation keeps the name Blizzard and its address under `decision:winter-rebrand/instance-name`.
