# Holding the fleet for a move

For `epic:winter-rebrand/automation-hold`.

## Account for old instructions (product:outstanding-assignments)

Before withdrawing a command, an operator can find work that might still invoke it and choose how to finish it.

Acceptance:

- The operator can distinguish a current workflow from older queued, paused or active assignments and recurring sources
  that still issue Blizzard commands.
- Before publishing a workflow, the operator can tell which existing assignments might switch automatically and defer
  publication until each affected assignment has a safe destination.
- Affected work can finish with the old command available or be deliberately replaced once. The operator can tell which
  assignments still need attention; previous attempts and evidence remain readable.

## Hold automatic work during a switch (product:automation-hold)

The operator can temporarily prevent the hub from issuing scheduled work or acting on the forge while clients, workflows
or repository addresses change. The hold is available on the original installation before the rename.

Acceptance:

- The operator can distinguish a pending hold from a confirmed one. Already running operations may finish; unknown
  outcomes require reconciliation. Operator inspection and deliberate binding changes remain available.
- Once confirmed, a restart cannot start a scheduled job or repeat a pending delivery. Releasing the hold restores the
  previous automation settings and resumes outstanding work once.
