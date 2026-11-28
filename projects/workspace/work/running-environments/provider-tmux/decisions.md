# Tmux provider decisions

## Corrections to the reference (decision:running-environments/provider-tmux/reference-corrections)

**Decider:** product owner

The provider departs from the reference wherever a requirement of this epic demands it, and only there; each departure
is a registered deviation in the spec.

- Failures reported:
  - A `list-sessions` failure other than "no server" fails the action instead of reading as no sessions
    (`product:service-control-outcomes`, `product:tmux-owned-recovery`).
  - A session still listed after `kill-session` fails the stop instead of counting as stopped
    (`product:tmux-owned-recovery`).
  - Doctor checks that a login shell finds `winter`, which panes need for their scope
    (`product:tmux-terminal-services`).
- Exact targets:
  - Every tmux target is the exact, colon-terminated session name, never tmux's prefix match
    (`product:tmux-owned-recovery`).
- Preflight before launch:
  - A `cwd` outside its scope root refuses the launch or restart (`product:tmux-launch-behavior`).
  - A declared env file that is missing refuses the launch before any pane changes (`product:tmux-launch-behavior`).
- Type-forced changes:
  - A port outside 1–65535 is not reported, since status ports are `u16` (`product:tmux-observation`).
  - A log line whose timestamp does not parse has no timestamp and keeps its whole text, since log records carry a
    parsed time (`product:aggregate-service-logs`).

## Session reconciliation (decision:running-environments/provider-tmux/session-reconciliation)

**Decider:** product owner

An existing session is left as the reference leaves it: a whole-scope `up` of an owned running session changes nothing
and succeeds, a partial `up` skips a selected service whose pane is missing, and a layout hook that fails after creating
two or more windows keeps the session and reports the failure. A partial `up` also starts the selected services'
same-scope `depends_on`, transitively, which the reference did not, so a selected service never waits on a dependency
nobody starts. `session_prefix` is deprecated: it still overrides the workspace's `service_prefix`, and loading a file
that sets it warns that it is deprecated.

## Recovery identity and platforms (decision:running-environments/provider-tmux/recovery-identity)

**Decider:** product owner

A session is this workspace's only when it carries the workspace and scope marks the provider writes at creation; a
session of the expected name without them is refused for `up`, `down`, and `restart`, with guidance, rather than
adopted. Sessions left under an earlier prefix, or after the declarations are lost, are reported by doctor alone and
never stopped by an action. Recovery, which signals a pane's descendants, is supported on Linux only, through `pgrep`
and `ps`, until macOS is verified; on any other system the provider refuses to signal and tells the person how to stop
the processes by hand. The reference adopted any session of the name and reaped on every system; the owner judges an
unproven session and an unverified platform no ground for killing processes.

## Log mode support (decision:running-environments/provider-tmux/log-mode-support)

**Decider:** product owner

`log = "memory"` is refused when the declarations load. A file-mode service keeps its capture when `restart` relaunches
it. `max_rotations = 0` disables rotation, so the log grows without bound, and `retention_seconds = 0` disables pruning,
as the reference's example file documents. Pane follow and workspace-scope logs stay as the reference has them. The
reference accepted memory mode and captured nothing, dropped capture on restart, and gave 0 the opposite meaning in its
code; the owner wants no accepted mode that discards logs and the documented meaning of 0.

## No environment entry points (decision:running-environments/provider-tmux/no-entry-points)

**Decider:** product owner

The provider creates no `up`, `down`, `status`, or `restart` links in an environment's root; the `winter service`
commands are the only way to operate its services. The reference's tmux extension links them from its `on_env_init`
hook; the owner judges them of no use, so nothing replaces that hook.
