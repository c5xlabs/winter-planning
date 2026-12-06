# Process-compose provider decisions

## Corrections to the reference (decision:running-environments/provider-process-compose/reference-corrections)

**Decider:** product owner

The provider departs from the reference where a requirement demands it; everywhere else it reproduces the reference
under `decision:visible-gap-policy`. Each correction is marked in the spec as a registered deviation under this
decision.

Observation:

- Supervisor output that does not parse fails the action and is never read as a stale instance
  (`engineering:process-compose-observation-fidelity`).
- `status` of a stale instance fails instead of reporting every service stopped (`product:process-compose-observation`).
- A computed port outside 1..=65535 is left out of status (`product:process-compose-observation`).

Logs:

- `logs` refuses a wildcard scope and never takes a scope from the caller's `WINTER_ENV`
  (`product:process-compose-feature-limits`).
- Follow serves every selected scope and service fairly (`product:process-compose-observation`).
- Follow detects truncation and replacement by inode and first line (`product:process-compose-observation`).

Selection:

- A pattern `down` or `restart` resolves against declared services; only a whole-scope `down` reaches an undeclared
  process (`product:precise-service-selection`).
- `restart` checks every operand before any restart (`product:precise-service-selection`).

Recovery and state:

- `down` without the supervisor binary reaps a dead daemon's session and names what it left running
  (`product:process-compose-recovery`).
- A `down` or `restart` of a scope whose root is gone warns that it runs without the scope lock, so a concurrent action
  on that scope is not excluded (`product:process-compose-recovery`).
- The provider writes `.gitignore` with `*` in the workspace scope's state directory, replacing the removed manifest
  exclude (`product:process-compose-instances`).

Declarations:

- `declared` validates, so a file with only violations leaves the provider out of `service catalog`
  (`product:service-declaration-continuity`).

## Portable declaration behavior (decision:running-environments/provider-process-compose/portable-declarations)

**Decider:** product owner

The provider keeps the reference's refusals at load: an empty or blank `cmd`, a `log` or `uptime` health probe, and a
cross-scope `depends_on` each fail the declaration file with a message naming the construct. It adopts the tmux
provider's env-key check: a `[service.env]` key that is not a shell name (`[A-Za-z_][A-Za-z0-9_]*`) is a violation,
which here fails the load like every other violation; the reference exported it unchecked. Probe targets keep the
reference's handling: `${NAME}` is substituted at render time from the `up` call's launch environment, `[service.env]`
is not consulted, an unset name fails the `up` before any launch or update, the substituted target is persisted in the
scope's `config.json`, a `cmd` probe runs in the supervisor's environment, and a refreshed value that a probe target
references changes that process's definition, so the next `up` restarts it. Serves
`product:process-compose-feature-limits` and `product:process-compose-launch`.

## Supervisor compatibility (decision:running-environments/provider-process-compose/supervisor-compatibility)

**Decider:** product owner

process-compose 1.122.0 is the baseline. `up` reads `process-compose version` before its first supervisor call and
refuses a version older than 1.122.0, or one it cannot read, naming the found and the required version; doctor reports
the same check, and no other action checks the version. The readiness probe's failure threshold is derived from the `up`
budget, one probe per second, rather than the reference's fixed 120. The rest follows the reference as observed on
1.122.0: `[service.restart]` alone sets the native restart policy, and `[service.startup]` maps to `on_failure` for the
process's lifetime only when `[service.restart]` is absent; a restart truncates the process's log file, so earlier
output is not kept; the control socket path limit is 107 bytes on every system; control calls carry no timeout of the
binary's own, so an unresponsive daemon is bounded only by the supervisor's client; and `project update` keeps unchanged
processes, restarts changed ones, and stops and removes undeclared ones. Serves
`product:process-compose-feature-limits`, `product:process-compose-launch`, and `product:process-compose-observation`.

## Recovery platforms (decision:running-environments/provider-process-compose/recovery-platforms)

**Decider:** product owner

Stale-instance recovery is supported on Linux only. The ownership evidence is the daemon's session id, found by a
`/proc` scan for the `process-compose` process whose arguments hold the scope's socket path and recorded once after
launch; a recorded session whose leader is gone is reaped with SIGTERM, a 3-second grace, then SIGKILL, and a leader
that is alive is refused as unresponsive. On any other system the binary records no session and signals nothing:
recovering a stale instance refuses, keeps the socket file, names the scope and the socket, and gives guidance to stop
the daemon's processes by hand, remove the socket file, and run `down` again; the reference scanned a `/proc` that was
absent and reported only a warning. A missing or unreadable recorded state authorizes no signal on any system. Serves
`product:process-compose-recovery`.
