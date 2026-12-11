---
epic: agent-ready-operation/context-quality
refinement: final
status: delivered
external: github:paul-gross/winter#716
---

# Check the guidance and declarations being changed

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md).

## The problem

An author can make guidance look right inside one workspace while leaving undeclared dependencies, oversized injected
context, or service references that name nothing for the next consumer. A check that reads the wrong files, or an
exemption that hides more than intended, is worse than a failure, because the author trusts the clean result.

## The outcome

`winter lint` checks the content of a feature environment, a project's source checkout, several of either, or just the
files an author has changed and not yet pushed. It runs the reference tool's built-in checks, now compiled into the
binary, together with the workspace's and adopted extensions' lint programs. Exemptions declared in the checked content
or in workspace configuration suppress findings after the fact, are counted, and can be shown; a stale exemption is
warned about. Behaviour matches the reference tool's, except where the platform's made decisions change an input: the
dependency graph is read in-process, and service references are checked against the built-in providers and the
workspace's own `.winter/config.toml` only.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`
- `epic:parallel-workspaces/environment-lifecycle`, for the feature environments a scope names
- `epic:agent-ready-operation/extension-declarations`, for the extension set, adoption, and each manifest's `requires`
  and `[lint]`
- `epic:agent-ready-operation/dependency-graph`, whose graph the dependency check reads
- `epic:agent-ready-operation/executable-extensions`, whose lint runners start the workspace and extension lint programs
- `epic:running-environments/service-orchestration`, whose merged catalog the service-reference check reads
- `epic:parallel-workspaces/component-runtime`, whose command surface and output formats fix `winter lint`'s options,
  its bare-name scopes, `WINTER_INVOCATION_CWD`, and its event names

## What this epic is not

Workspace health checks belong to `epic:agent-ready-operation/workspace-diagnostics`. Lint reports; it never rewrites
content, installs a missing dependency, or starts a service.
