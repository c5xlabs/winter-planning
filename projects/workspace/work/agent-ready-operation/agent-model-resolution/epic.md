---
epic: agent-ready-operation/agent-model-resolution
refinement: final
status: in-progress
external: github:paul-gross/winter#561
---

# Explain the model selected for each agent

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md). Supports
harness projection and agent configuration inspection.

## The problem

A harness engineer can change a tier or personal override and still be unsure which model an installed agent will use.
Native reasoning settings and permission controls differ across harnesses, so apparently portable settings can conceal
different behavior.

## The outcome

The engineer can configure canonical agents and inspect each harness's resolved model, effort, and winning source before
installing it. Invalid mappings are visible, and a tool restriction a harness cannot carry is dropped with a warning
unless the agent sets that harness's own access setting.

## Depends on

- `epic:agent-ready-operation/extension-declarations`
- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/workspace-bootstrap`, whose `ws init` standalone target gains the override check
- `epic:parallel-workspaces/component-runtime`, whose command surface gains `winter agents`

## Left for later

`epic:agent-ready-operation/harness-projection` owns installed artifacts and their drift;
`epic:agent-ready-operation/workspace-diagnostics` owns the health-check presentation. Dashboard presentation belongs to
`epic:workspace-dashboard/agent-view`.

## What this epic is not

- A live model marketplace, vendor availability guarantee, or automatic ranking of vendor capabilities.
- An agent launcher or Fleet execution-placement policy.
