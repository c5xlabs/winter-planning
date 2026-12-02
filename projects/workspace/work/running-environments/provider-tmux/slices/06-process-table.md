---
name: process-table
external: github:paul-gross/winter#452
depends-on:
  - module-scaffold
---

# The process table and bounded termination of a pane's descendants

Adds `services/tmux/processes.rs` of [stop-and-recovery.md](../spec/stop-and-recovery.md): `ProcessTable` over `pgrep`
and `ps`, `ProcessError`, `terminate`, `Terminated`, and `TerminationFailure`, with the Linux-only platform rule.
Delivers the graceful-then-escalated termination, the unsent-signal warning, and the unreadable-table and
unsupported-system failures of `product:tmux-owned-recovery`, under `engineering:tmux-process-ownership`. The pgrep and
ps failure readings and the refusal off Linux are registered deviations under
`decision:running-environments/provider-tmux/recovery-identity`. Signals, sleeps, and the operating system's name,
`ProviderHost::os()`, are `call.host`'s
([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain, `ProviderHost`).

## Change

- `services/tmux/processes.rs` holds the base environment `B` of sessions-and-launch.md, Base environment and scope
  sources: the environment `OsPrograms` gives every child, from `call.snapshot`, with `MANAGED_NAMES` removed. It is
  `pub` and re-exported as `tmux_base_environment`, permanently; `launch-environment` and the later flows read it.
- The OS table runs `pgrep -P <pid>` and `ps -o etimes= -p <pid>` as `Program::Argv`, looked up on `B`'s `PATH`, with
  `B` as their environment, stdin null, output captured; a program not found is `Missing`.
- `children`: exit 0 gives the decimal pids of stdout, exit 1 none, exit 2 or more `Failed`. `elapsed`: a trimmed
  decimal is `Some`, empty or not decimal is `None`, a non-zero exit with stderr is `Failed`.
- Descendants are walked depth first, each child's descendants before the child, the root excluded; "has a child" is
  `children(pid)` non-empty.
- `terminate(table, host, roots)` runs Termination's steps 0 to 6: when `host.os()` is not `"linux"` it answers
  `Unsupported` with that name and signals nothing; otherwise TERM to every descendant, one 1 s sleep, a second walk,
  KILL to every descendant of it. `NoSuchProcess` is ignored; `NotPermitted` and `Other` are kept in `unsent`. A
  `ProcessError` at any step stops the walk with `Inspection`. Nothing checks for survivors.
- An unsent entry renders as one warning line naming the pid, the signal, and the error, for the callers to write; an
  unsent signal never fails them.
- `ProcessTable`, its OS table, `ProcessError`, `terminate`, `Terminated`, and `TerminationFailure` are `pub` and
  re-exported by name from `lib.rs` as sessions-and-launch.md, Visibility, gives, permanently.

## Acceptance

- Unit tests over a table double and the in-memory host of `epic:running-environments/service-orchestration`: for root →
  a → b and root → c, TERM reaches b, a, then c; the root is never signalled; one 1 s sleep follows; a child d that
  appears under a during the sleep gets KILL.
- Unit tests: `NoSuchProcess` on TERM is ignored; `NotPermitted` on KILL is in `unsent` and the call is `Ok`; a
  `ProcessError` on the second walk is `Inspection`.
- A unit test of the platform rule with `os()` of the in-memory host set to `macos`: `terminate` answers
  `Unsupported("macos")`, and the table and the host record no call or signal.
- Unit tests of the OS table over a recording `RunPrograms`: pgrep exit 1 is no children; exit 2 is `Failed` with its
  exit and stderr; ps empty stdout is `None`; ps exit 1 with stderr is `Failed`; no pgrep on `PATH` is `Missing`.
- A unit test: `B` holds none of the five managed names that the snapshot sets, and every other name of it.
- A unit test of the warning line: it names the pid, `TERM` or `KILL`, and the error.
- `cargo dev gate slice` exits 0.

## Out of scope

- Which pids each action passes and what it does with the result: `up`, `startup-retries`, `down`, and `restart`.
