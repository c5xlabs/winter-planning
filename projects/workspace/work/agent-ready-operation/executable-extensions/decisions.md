# Executable contribution decisions

## Shared protocol integration (decision:agent-ready-operation/executable-extensions/protocol-integration)

**Decider:** Platform and Workspace engineering with the product owner

Workspace consumes no shared Platform protocol: the executable contributions are the hooks and checks of the manifest
`decision:agent-ready-operation/extension-declarations/manifest-policy` keeps.

## Hook order and failure policy (decision:agent-ready-operation/executable-extensions/hook-policy)

**Decider:** product owner and lifecycle engineering

Hooks run in adoption order, and a non-zero exit is a repository error naming the hook and its code. All hooks are
skipped when `adopt_extensions = "none"`. A failing hook never stops a later extension's, and every run starts each hook
again, with no retry.
