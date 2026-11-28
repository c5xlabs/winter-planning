---
epic: agent-ready-operation/executable-extensions
refinement: outline
status: planned
---

# Run external workspace contributions deliberately

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md). Supports
extension activation, lifecycle contributions, and diagnostics.

## The problem

An engineer needs an extension's hooks and checks without allowing a broken plugin to take over Workspace or hang an
unattended agent. The existing Python callbacks and arbitrary UI objects cannot be a compatibility promise for the Rust
component.

## The outcome

The engineer can inspect contributions without running them, authorize external execution, and distinguish refused,
failed, and interrupted contributions.

## Depends on

- `epic:parallel-workspaces/component-runtime`
- `epic:parallel-workspaces/workspace-configuration`
- `epic:rust-adoption/parity-validation`
- `epic:running-environments/resource-provisioning`

## Left for later

No extension supplies a service provider (`decision:builtin-service-providers`) or a provision handler
(`decision:workspace-provision-handlers`), and `epic:parallel-workspaces/environment-lifecycle` owns environment
transitions. Dashboard contribution scope belongs to `epic:workspace-dashboard/contributions`; this epic supplies an
execution boundary, not a new UI extension model.

## What this epic is not

- An embedded Python interpreter, Python import compatibility layer, or fallback to the legacy CLI.
- A finalized shared Platform extension API or arbitrary backend flag passthrough.
