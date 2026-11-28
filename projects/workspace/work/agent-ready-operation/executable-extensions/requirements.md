# Executable contribution requirements

For `epic:agent-ready-operation/executable-extensions`.

## Inspect before execution (product:inspect-contributions)

An engineer can discover an extension's declared executable contributions without granting permission to run them.

Acceptance:

- Inspection identifies the extension, executable purpose, source, and activation state.
- Reading declarations, context, or help does not import a plugin, invoke registration code, run hooks, or run checks.
- A missing, disabled, or unreadable contribution is distinguished from a contribution that ran and returned no results.

## Complete or stop external work (product:controlled-execution)

An unattended agent can tell whether an external contribution completed or failed, and does not mistake executable
chatter for a Workspace result. Workspace runs external work as the reference tool does, with no time or output limit of
its own except on an environment lookup command, under
`decision:agent-ready-operation/executable-extensions/execution-policy`.

Acceptance:

- Launch failure, refusal, unsuccessful exit, invalid response, timeout, and cancellation are distinguishable outcomes.
- A failing contribution does not hide unrelated target outcomes or prevent supported inspection and recovery commands.
- Execution identifies the effective workspace, extension, scope, writable asset location, and interaction policy.
- Cancellation and the one execution limit report unfinished work and known partial effects; they do not claim to roll
  back an external program's changes.
- External work other than an environment lookup command has no execution or output limit, and a timeout is an outcome
  of that command only. Interaction policy is explicit under
  `decision:agent-ready-operation/executable-extensions/execution-policy`.

## Observe lifecycle contributions (product:lifecycle-contributions)

An engineer can rely on hooks running at declared workspace and environment phases, including when setup or teardown
fails. The failure policy is visible before destructive work begins.

Acceptance:

- Workspace reconciliation runs its workspace hook once per requested workspace reconciliation, before any subsequent
  environment loop; environment-only reconciliation does not silently run that workspace hook.
- Environment initialization exposes the assigned environment identity and reports whether structural prerequisites
  completed before its hook is attempted or skipped.
- Environment destruction attempts its applicable hooks while the target worktrees still exist; strict failure stops
  their removal, and non-strict continuation reports the failure and remaining effects.
- Hook order, repeat-run behavior, and sibling-failure continuation are declared rather than inferred from dependency
  names; `decision:agent-ready-operation/executable-extensions/hook-policy` owns the unresolved choices.
- Hooks do not silently replace the provisioning phases owned by `epic:running-environments/resource-provisioning`.
