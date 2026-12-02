---
epic: agent-ready-operation/extension-declarations
refinement: final
status: in-progress
external: github:paul-gross/winter#559
---

# Know which repositories are extensions and what they declare

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md). Supports
extension activation, executable contributions, agent configuration, harness projection, and the dependency graph.

## The problem

An engineer can clone a repository for its data without intending to adopt its hooks or agents. Today repository names,
manifest names, prefixes, and adoption modes give different answers about which repositories are extensions and what
each one contributes, so every command that reads extensions can disagree with the others.

## The outcome

Every command that consumes extensions takes one answer, from configuration and each repository's manifest, to which
repositories act as extensions, where their contributions come from, and which kinds of contribution each is adopted
for, reached without running any extension's code.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`
- `epic:parallel-workspaces/component-runtime`, whose `RepoMessage` gains the manifest failure
- `epic:parallel-workspaces/workspace-bootstrap`, whose `ws init` and `ws prune` steps it re-expresses
- `epic:parallel-workspaces/coordinated-git`, whose `ws status` it re-expresses

## Left for later

`epic:parallel-workspaces/repository-catalog` owns declaring and locating repositories and
`epic:parallel-workspaces/workspace-bootstrap` acquiring them; `epic:parallel-workspaces/reproducible-inputs` owns
selected refs and locks. `epic:agent-ready-operation/harness-projection` owns projecting and retracting an extension's
skills and agents, `epic:agent-ready-operation/extension-management` its exclude lines and context rows, and
`epic:agent-ready-operation/agent-model-resolution` the override check;
`epic:agent-ready-operation/executable-extensions` owns running its hooks and checks.

## What this epic is not

- A package registry, transitive dependency installer, dependency version solver, or replacement git workflow.
- A trust or review gate on execution: adoption follows the repository's declaration and `adopt_extensions` alone.
