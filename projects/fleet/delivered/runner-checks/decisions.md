# Runner checks

## Agent shortcuts (decision:runner-checks/hooks)

**Decider:** product

**Open.** Once explicit shell nodes are working, consider post-agent checks that return failures to the same agent and
pre-agent checks that divert failures to another graph. This blocks only optional shorthand for `epic:runner-checks`.

## Workspace continuity (decision:runner-checks/handoff)

**Decider:** engineering

Escalate a route-releasing migration directly into or out of shell work before releasing the workspace. The current
handoff cannot transfer uncommitted edits, so a fresh checkout could verify different work.

## Activation (decision:runner-checks/activation)

**Decider:** engineering

Land additive contracts and dormant execution first, then admit shell graphs at mint only once both daemons and the
operator surfaces are complete. Retain the capability check permanently because old runners still serve agent graphs
during the supported skew window.

## What counts as changed (decision:runner-checks/changed)

**Decider:** product

Count both commits absent from the configured base branch and uncommitted worktree changes so the runner checks the
agent's work even before it commits.

## No checks to run (decision:runner-checks/empty)

**Decider:** product

Skip unmatched names so a graph can serve projects that define different checks. If no checks run, report
`No checks run` and pass, regardless of why the selection was empty.
