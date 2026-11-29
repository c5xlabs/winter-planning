# Workspace dashboard engineering requirements

For `initiative:workspace-dashboard`.

## Coherent observation generations (engineering:dashboard-observation-consistency)

Accepted dashboard updates bind one effective configuration generation to its target identities and freshness metadata;
older completions cannot overwrite newer accepted state or resolve an action against a different generation unnoticed.
Read-only CLI and dashboard observations share the owning capabilities' meaning, not independently inferred status.
Serves `product:workspace-dashboard/overview/dashboard-workspace-overview`,
`product:workspace-dashboard/overview/dashboard-freshness`, and
`product:workspace-dashboard/agent-view/dashboard-agent-inspection`.

## Bounded work and teardown (engineering:dashboard-work-lifecycle)

Refresh and detail work have bounded concurrency and cancellation-aware completion; detached views and a closed terminal
receive no late UI updates. Contributor failure is isolated at its owner boundary, and rendered repository content is
data rather than executable or implicitly interpreted control content. Serves
`product:workspace-dashboard/overview/dashboard-repository-detail`,
`product:workspace-dashboard/overview/dashboard-freshness`, and
`product:workspace-dashboard/keymap/dashboard-keyboard-control`.

## Dashboard session tracing (engineering:dashboard-session-tracing)

With tracing on, the `winter dashboard` command span is the session span: parented on the caller's `TRACEPARENT`, ended
when the app returns, and exported at exit. Each refresh, detail load, agent view load, and reconciliation run is a root
span named `dashboard <purpose>`, in a new trace with no parent, carrying a span link to the session span and
`winter.command` equal to `winter dashboard`; the git, service, and child-process spans the work starts nest under it.
An unsampled session records no roots.

A background exporter sends the spans ended since the last flush about every 5 s, one request per flush and none when
nothing ended. Ending a span never waits on a flush, flushes never overlap, and a failed flush drops its batch without a
dashboard notice. The exporter never keeps the process alive. Quitting stops it within 100 ms in total, then sends the
final batch holding the session span and every root ended since the last flush; a flush still in flight at the cap means
the final batch, session span included, is dropped.

Acceptance:

- Against a collector that never answers, the exporter adds at most 100 ms to quitting the dashboard.
- A session with three manual refreshes exports three `dashboard refresh workspace` roots, each linked to the session
  span and none parented on it.
