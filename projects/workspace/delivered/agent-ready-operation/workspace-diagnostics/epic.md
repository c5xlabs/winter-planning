---
epic: agent-ready-operation/workspace-diagnostics
refinement: final
status: delivered
external: github:paul-gross/winter#706
---

# Diagnose a workspace before repairing it

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer whose agent workflow just failed cannot readily tell a missing repository from a worktree on the wrong
branch, stale harness guidance, an invalid provision declaration, or a service provider that cannot run. Guessing at a
repair risks unrelated work, and an unattended agent repeats setup without learning what was wrong.

## The outcome

`winter doctor` runs the reference tool's checks in its order and reports each result with its source, status, message,
and, on failure, a remediation; it repairs nothing. Workspace and extension owners add their own checks through the
probe programs that `epic:agent-ready-operation/executable-extensions` runs. Three of the reference's checks change with
the platform: the Python version check is gone, the service providers built into the binary report their own checks in
place of the capability check, and only the workspace's own `[provision]` table is validated.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`
- `epic:parallel-workspaces/environment-lifecycle`, for the environment registry the port checks compare
- `epic:agent-ready-operation/extension-declarations`, for the extension set and the manifest load
- `epic:agent-ready-operation/executable-extensions`, whose probe runners start the workspace and extension probes
- `epic:agent-ready-operation/harness-projection`, whose drift checks give the skill and agent results
- `epic:agent-ready-operation/agent-model-resolution`, whose walk of the known agents the agent name and override
  results are built from; those two results, like the provision result, keep the reference tool's own judgement
- `epic:running-environments/resource-provisioning`, whose `[provision]` table the provision check reads
- `epic:running-environments/service-orchestration`, whose providers' doctor checks take the capability check's place
- `epic:parallel-workspaces/component-runtime`, whose command surface and output formats fix `winter doctor [--json]`
  and its event names

## What this epic is not

Content convention checking belongs to `epic:agent-ready-operation/context-quality`. Reconciliation, provisioning, and
service startup remain explicit commands, never a side effect of a check.
