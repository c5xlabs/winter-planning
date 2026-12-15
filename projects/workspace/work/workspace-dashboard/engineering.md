# Workspace dashboard engineering requirements

For `initiative:workspace-dashboard`.

## Plugin examples and verification (engineering:plugin-verification)

Each supported kind has a matching example in `context dashboard` and a scratch exercise in
`workspace:manual-dashboard`. Use local stand-ins under a temporary home, including for personal plugin discovery,
terminal handoff and plugin failures. Never launch the operator's actual plugins, editor, browser or clipboard.

Acceptance:

- The exercise records the selected identity, visible result, failure recovery and terminal restoration without copying
  private targets into diagnostics. `workspace:architecture` checks the contributor context.
- The background stand-in writes its session id and whether it can open `/dev/tty` to a scratch evidence file. Verify
  that its session differs from the dashboard's and the open fails. For terminal handoff, verify that the stand-in owns
  the foreground at entry and the dashboard regains it on return.
- Scripted dashboard tests control domain time. Component checks of real child ownership use only the isolated
  program-port fixtures permitted by the target's testing policy. If a fixture needs a new permission, keep the
  real-process check in the scratch exercise. Each change passes `workspace:slice-gate` before handoff and
  `workspace:full-gate` before merge.

## Coherent observation generations (engineering:dashboard-observation-consistency)

Each accepted refresh, detail load, and agent view load is read from one loaded configuration, and the dashboard and the
matching read-only command read the same owning capability rather than inferring status of their own. Serves
`product:workspace-dashboard/overview/dashboard-workspace-overview` and
`product:workspace-dashboard/agent-view/dashboard-agent-inspection`.

Acceptance:

- With the same workspace and configuration, the overview's marks for each worktree, source checkout, and standalone
  agree with `ws status --json`, and the agent view's values agree with `winter agents`.

## Bounded work and teardown (engineering:dashboard-work-lifecycle)

Refresh and detail work run with bounded concurrency, and a screen that has closed receives no late update. Rendered
repository content is data: a control character in a branch name, commit subject, path, or failure message is never sent
to the terminal as one. Serves `product:workspace-dashboard/overview/dashboard-repository-detail` and
`product:workspace-dashboard/overview/dashboard-freshness`.

Acceptance:

- A commit subject holding an escape sequence is shown with the sequence made visible, and the terminal's state is
  unchanged.

## Dashboard session tracing (engineering:dashboard-session-tracing)

With tracing on, the `winter dashboard` command span is the session span: parented on the caller's `TRACEPARENT`, ended
when the app returns, and exported at exit. Each refresh, detail load, agent view load, and reconciliation run is a root
span, in a new trace with no parent, carrying a span link to the session span and `winter.workspace.command` equal to
`winter dashboard`; the git, service, and child-process spans the work starts nest under it. The roots are named as the
reference names them: `dashboard refresh workspace`, `dashboard refresh worktree`, `dashboard refresh standalone`,
`dashboard load repo detail`, `dashboard load agent matrix`, and `dashboard ws init`. An unsampled session records no
roots.

A background exporter sends the spans ended since the last flush about every 5 s, one request per flush and none when
nothing ended. Ending a span never waits on a flush, flushes never overlap, and a failed flush drops its batch without a
dashboard notice. The exporter never keeps the process alive. Quitting stops it within 100 ms in total, then sends the
final batch holding the session span and every root ended since the last flush; a flush still in flight at the cap means
the final batch, session span included, is dropped.

Acceptance:

- Against a collector that never answers, the exporter adds at most 100 ms to quitting the dashboard.
- Opening the dashboard and refreshing three times before the first poll exports four `dashboard refresh workspace`
  roots, each linked to the session span and none parented on it.
