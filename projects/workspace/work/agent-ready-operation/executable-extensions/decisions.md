# Executable contribution decisions

## Shared protocol integration (decision:agent-ready-operation/executable-extensions/protocol-integration)

**Decider:** Platform and Workspace engineering with the product owner

Workspace keeps the reference tool's `winter-ext.toml` manifest for hooks and checks, without the provider slot that
`decision:builtin-service-providers` removes or the provision handlers that `decision:workspace-provision-handlers`
removes. It consumes no shared Platform protocol.

## Execution policy (decision:agent-ready-operation/executable-extensions/execution-policy)

**Decider:** Workspace engineering and the product owner

External programs run as the reference tool runs them: the parent environment and standard input inherited, no output
limit, and no timeout on extension work except the 30 s cap on an env band command entry. Standard input is closed only
where the reference tool closes it, for an env band command entry and for an init run started inside the dashboard; the
invocation contract spec holds the per-seam rows.

## Hook order and failure policy (decision:agent-ready-operation/executable-extensions/hook-policy)

**Decider:** product owner and lifecycle engineering

Hooks run in adoption order, and a non-zero exit is a repository error naming the hook and its code. All hooks are
skipped when `adopt_extensions = "none"`.
