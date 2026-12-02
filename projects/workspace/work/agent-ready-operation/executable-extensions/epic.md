---
epic: agent-ready-operation/executable-extensions
refinement: final
status: in-progress
external: github:paul-gross/winter#563
---

# Run external workspace contributions deliberately

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md). Supports
extension activation, lifecycle contributions, and diagnostics.

## The problem

An engineer needs an extension's hooks and checks without allowing a broken plugin to take over Workspace. The existing
Python callbacks and arbitrary UI objects cannot be a compatibility promise for the Rust component.

## The outcome

The engineer can rely on an extension's hooks and checks running at their declared points, read from each failure's
message whether it was refused, failed to launch, or exited unsuccessfully, and read an extension without running its
code.

## Depends on

- `epic:parallel-workspaces/component-runtime`
- `epic:parallel-workspaces/workspace-configuration`
- `epic:rust-adoption/parity-validation`
- `epic:running-environments/resource-provisioning`, for `ws destroy --strict` alone; the destroy hook lands without it
- `epic:agent-ready-operation/extension-declarations`
- `epic:parallel-workspaces/workspace-bootstrap`, whose `ws init` gains the workspace hook
- `epic:parallel-workspaces/environment-lifecycle`, whose env init and `ws destroy` gain theirs
- `epic:parallel-workspaces/repository-catalog`, whose program port changes
- `epic:agent-ready-operation/extension-management`, for the recorded scenarios of bare `ws init` alone: with an
  extension that has a manifest, the reference also writes its exclude lines and context file in that run; every other
  slice lands without it, and the fixture extension declares no skills or agents, so those scenarios do not wait for
  `epic:agent-ready-operation/harness-projection`
- `epic:agent-ready-operation/harness-projection`, for the recorded scenarios of a manifest that fails to load alone:
  the reference reports the failure from its skill and agent passes in the same run

## Left for later

No extension supplies a service provider (`decision:builtin-service-providers`) or a provision handler
(`decision:workspace-provision-handlers`), and `epic:parallel-workspaces/environment-lifecycle` owns environment
transitions. Dashboard contribution scope belongs to `epic:workspace-dashboard/contributions`; this epic supplies an
execution boundary, not a new UI extension model. `ext new` and `ext verify` are not reproduced: the `ext` group goes
under `decision:builtin-service-providers`, as `epic:running-environments/service-orchestration` gives, which settles
the `scaffold-command` question the delivered command surface left to this epic.

## What this epic is not

- An embedded Python interpreter, Python import compatibility layer, or fallback to the legacy CLI.
- A finalized shared Platform extension API or arbitrary backend flag passthrough.
