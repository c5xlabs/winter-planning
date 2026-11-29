# Executable contribution requirements

For `epic:agent-ready-operation/executable-extensions`.

## Read without executing (product:read-without-execution)

An engineer can read an installed extension without running any of its code.

Acceptance:

- Reading declarations, context, or help does not import a plugin, invoke registration code, run hooks, or run checks.

## Report external work (product:controlled-execution)

An unattended agent can tell whether an external contribution completed or failed, and does not mistake executable
chatter for a Workspace result. Workspace runs extension work as the reference tool does, with no time or output limit
of its own except on an environment lookup command, under
`decision:agent-ready-operation/executable-extensions/execution-policy`.

Acceptance:

- Refusal, launch failure, unsuccessful exit, and invalid response each produce a message saying which occurred; as in
  the reference tool, they share one repository error or check failure, with no separate result kind.
- A failing contribution does not hide unrelated target outcomes or prevent supported inspection and recovery commands.
- Each invocation identifies its effective workspace, extension, scope, and writable asset location as the invocation
  contract's signals give per seam; the asset location is named, not promised to exist, and a workspace-scope child
  inherits an ambient `WINTER_ENV`, as in the reference tool. Interaction follows the policy the invocation contract
  states rather than being signalled.
- An environment lookup command that reaches its 30 s limit is reported as timed out, without a claim to have rolled
  back its effects. No other extension work has a time or output limit, so timeout is an outcome of that command only.

## Observe lifecycle contributions (product:lifecycle-contributions)

An engineer can rely on hooks running at declared workspace and environment phases, including when setup or teardown
fails. The failure policy is visible before destructive work begins.

Acceptance:

- Workspace reconciliation runs its workspace hook once per requested workspace reconciliation, before any subsequent
  environment loop; environment-only reconciliation does not silently run that workspace hook.
- Environment initialization exposes the assigned environment identity and runs its hook after the structural step even
  when a worktree or source checkout failed, as in the reference tool; the hook's result is reported alongside those
  errors, and no hook is skipped for a failed prerequisite.
- Environment destruction attempts its applicable hooks while the target worktrees still exist; strict failure stops
  their removal, and non-strict continuation reports the failure and remaining effects.
- Hook order, repeat-run behavior, and sibling-failure continuation are declared rather than inferred from dependency
  names; `decision:agent-ready-operation/executable-extensions/hook-policy` owns the unresolved choices.
- Hooks do not silently replace the provisioning phases owned by `epic:running-environments/resource-provisioning`.
