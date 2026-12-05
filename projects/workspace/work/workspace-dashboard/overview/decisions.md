# Workspace overview decisions

## Corrections to the reference (decision:workspace-dashboard/overview/reference-corrections)

**Decider:** product owner

The overview departs from the reference tool in the places below and reproduces it everywhere else, under
`decision:visible-gap-policy`; each is a registered deviation marked in the spec.

- A refresh or detail load that finishes after a newer one started is discarded rather than shown, where the reference
  shows whichever finishes last.
- Each project's source-checkout marks show in every layout, where the reference shows them only with repositories as
  rows.
- A tmux session the dashboard cannot probe is shown as unknown, where the reference shows it as stopped: tmux cannot be
  started, ends with an error other than the session being absent, or gives no answer within 2 s.
- The tmux badge asks for the session the tmux provider itself names for the environment, honouring a declared
  session-name prefix, and matches that name exactly, where the reference builds the name from the service prefix alone
  and accepts a session whose name only starts with it, so `alpha` reads running while only `alpha2` is up. When the
  provider's declarations cannot be loaded, the session is shown as unknown.
- The 30-second poll of the overview or of a detail starts no refresh while one is still running there, where the
  reference starts another every 30 seconds and shows whichever finishes last. An explicit refresh still starts at once
  and replaces the running one.
- Cycling the layout keeps the same environment and repository selected, where the reference keeps the cursor's row and
  column, which can land on another environment or repository.
- A worktree or standalone the workspace does not hold is shown as absent, where the reference shows it clean.
- A probe that fails is shown as unreadable and kept in the session's failure history. The reference shows a failed
  worktree as absent, drops a failed standalone's row, drops an environment whose own probe fails, shows a failed source
  checkout as clean, and logs these failures to its log file alone; and where a whole refresh fails mid-session it
  blanks every panel, where the overview keeps the last refresh it showed and marks it stale.

## Session error retention (decision:workspace-dashboard/overview/error-retention)

**Decider:** product owner and engineering

Session errors follow the reference tool: an unbounded in-memory list for the session, with a clear action. Nothing is
persisted or exported.
