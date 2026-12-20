---
epic: feature-removal/default-delivery
refinement: outline
status: planned
---

# The default graph becomes a setting

Part of `initiative:feature-removal`; its requirements are inline below.

## The problem

Work that arrives without naming a graph starts on the one called `default-delivery`. The name is fixed in what the hub
ships, so an operator who wants new work to start somewhere else has to give their own graph that exact name. From then
on the shipped graph and theirs compete for it, and syncing the shipped graphs can replace the one they wrote. The name
also misleads: the shipped graph delivers nothing, and only sorts work into the graphs that do.

## The outcome

Each tenant has a setting that names the graph new work starts on. It is `default` unless the operator changes it, and
the graph the hub ships carries that name. `default-delivery` becomes an ordinary graph name that the hub no longer
ships or treats specially.

## What this epic is not

- A change to how the default graph sorts work, or to the graphs it sends work to.
- A default for each project. The setting covers the whole tenant.

## Requirements

### A default graph setting (product:default-graph-setting)

An operator names the graph that new work starts on, and can see and change that choice beside the tenant's other
settings.

Acceptance:

- Work that arrives without naming a graph starts on the graph the setting names, however it arrived.
- Changing the setting affects work that arrives afterwards; work already under way stays on its graph.
- The setting refuses a name no usable graph has, and says so.
- Work that arrives after the named graph has been retired is refused with a message that names the setting, rather than
  started on some other graph.

### `default` out of the box (product:default-graph-name)

A new tenant's work starts on a graph called `default` with nothing to configure.

Acceptance:

- A new tenant that sets nothing has its first work start on the shipped `default` graph.
- Syncing the shipped graphs never replaces a graph named `default-delivery`.

### Existing tenants keep their graph (product:default-delivery-kept)

An operator who upgrades finds new work still starting where it did before, until they choose otherwise.

Acceptance:

- After the upgrade, the setting of a tenant that already has a `default-delivery` graph names it.
- The upgrade notes say that the hub no longer updates `default-delivery`, and how to move to `default`.
