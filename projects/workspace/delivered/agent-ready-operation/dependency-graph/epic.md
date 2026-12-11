---
epic: agent-ready-operation/dependency-graph
refinement: final
status: delivered
external: github:paul-gross/winter#702
---

# Inspect declared module dependencies

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md).

## The problem

An extension author who cites another module's guidance cannot tell whether the reference will still resolve outside
their own workspace without knowing which modules are installed and what each one declares it needs. When every check
rebuilds that picture from the manifests itself, two checks can disagree about the same workspace and nobody notices.

## The outcome

`winter graph` lists every installed extension module with the dependencies its `winter-ext.toml` declares, as a
readable listing or as one JSON object, as the reference tool does. `winter lint`'s dependency check reads the same
graph in-process, so a person and the check see one picture. The graph reports declarations; it does not map every link
between context files or decide which dependencies are allowed.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`
- `epic:agent-ready-operation/extension-declarations`, whose extension set names the modules and whose manifest load
  gives each one's `requires`
- `epic:parallel-workspaces/component-runtime`, whose command surface and output formats already fix `winter graph`'s
  options and exit codes

## What this epic is not

Enforcing which dependencies are allowed belongs to `epic:agent-ready-operation/context-quality`. Installing a declared
dependency, or ordering hooks by it, is not a graph concern: `requires` is a content declaration only.
