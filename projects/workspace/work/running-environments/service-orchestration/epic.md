---
epic: running-environments/service-orchestration
refinement: final
status: in-progress
external: github:paul-gross/winter#411
---

# Operate services through one truthful interface

Part of `initiative:running-environments`; product requirements live in [requirements.md](./requirements.md). Supports
independently deliverable built-in providers and required-service provisioning checks.

## The problem

Engineers cannot trust a common command if selectors widen during dispatch, missing status looks ready, or stopping log
following kills the application. Each backend currently exposes different gaps behind the same command names.

## The outcome

The engineer selects services consistently across providers, understands partial starts and shutdowns, and obtains
attributable status and fair live logs without learning a second backend-specific public control interface.

## Depends on

- `epic:running-environments/scope-environment`

## Left for later

Each native provider is delivered by its own epic in this initiative. Service definitions contributed by an extension
manifest or the workspace configuration's `[[service]]` table are left for later; `decision:builtin-service-providers`
refuses them until a use case appears. Required-service checks and the service stop of `ws destroy` are
`epic:running-environments/resource-provisioning`'s, which calls this epic's dispatch. This epic adds the
`setup/service-discovery` and `setup/service-orchestration` topics of `epic:agent-ready-operation/context-navigation`.

## What this epic is not

- A Winter service daemon or a generic passthrough for arbitrary backend flags.
- An external provider contract: no extension supplies a service provider (`decision:builtin-service-providers`).
