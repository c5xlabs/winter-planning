---
epic: agent-ready-operation/harness-projection
refinement: final
status: in-progress
external: github:paul-gross/winter#562
---

# Deliver agent capabilities without overwriting local work

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md). Supports
supported-harness discovery, workspace initialization, and projection diagnostics.

## The problem

A harness engineer needs the same skills and agents on Claude Code, Codex, and OpenCode, but each discovers different
files, and generated copies can go stale.

## The outcome

The engineer can reconcile supported harness artifacts from canonical sources, inspect their condition, and recover from
invalid sources or interrupted writes without corrupting sources or files outside Winter's prefixes. Identity
differences between harnesses remain visible.

## Depends on

- `epic:agent-ready-operation/extension-declarations`
- `epic:agent-ready-operation/agent-model-resolution`
- `epic:parallel-workspaces/workspace-bootstrap`, whose `ws init` targets gain the projection steps
- `epic:parallel-workspaces/component-runtime`, whose `winter agents` gains the copy state
- `epic:agent-ready-operation/extension-management`, for the recorded scenarios of `ws init` alone: the reference writes
  an adopted extension's exclude lines and context file in the same run; every other slice lands without it

## Left for later

`epic:parallel-workspaces/workspace-bootstrap` owns the overall initialization entry point;
`epic:agent-ready-operation/workspace-diagnostics` owns aggregate health output.
`epic:rust-adoption/workspace-migration` owns migration authorization and `epic:rust-adoption/parity-validation` owns
adoption evidence across harness versions.

## What this epic is not

- A guarantee that every future harness version supports today's file layout or native permissions.
- Rewriting reusable procedure bodies into harness-specific workflows or launching agent sessions.
