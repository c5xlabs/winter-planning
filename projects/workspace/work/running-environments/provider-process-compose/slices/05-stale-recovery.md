---
name: stale-recovery
external: github:paul-gross/winter#485
depends-on:
  - supervisor-calls
  - epic:running-environments/service-orchestration
---

# Daemon identity, session reaping, and stale recovery

Adds the ownership evidence and the recovery built on it: Daemon identity of [instances.md](../spec/instances.md), and
Recover and Session reaping of [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md), over the process table,
signals, and `os` of `ProviderHost`
([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain). Delivers the stale-instance, ownership, reuse, and lost-state bullets of `product:process-compose-recovery` and
the signalling half of `engineering:process-compose-instance-authority`, under
`decision:running-environments/provider-process-compose/recovery-platforms`, whose refusal on systems other than Linux
is a registered deviation.

## Change

- The platform is `host.os()`: `"linux"` is Linux, and any other answer is another system.
- `record_identity(scope, socket)`, run after Launch: on Linux, it takes the first pid of `host.pids()` whose cmdline
  holds an argument equal to the socket path and whose `argv[0]` file name is `process-compose`, and then checks it:
  when its stat session equals the pid it becomes `sid` and `state.json` is replaced with `{sid, socket}`. No match, or
  a first match that is not a session leader, writes one warning that the daemon's session could not be recorded and
  crash recovery is limited, and `state.json` is not written; no later match is tried. On another system no scan is made
  and one warning says crash recovery is not supported on this system.
- `instance.rs` gains `InstanceState`. `read_state` reads `state.json` into it; any read, parse, or field error reads as
  no state. `recover` takes the `Instance` of `supervisor-calls`.
- `alive(pid)`: `Probe` answering `NoSuchProcess` is false, `NotPermitted` true, `Ok` true unless stat state is `Z`.
- `reap(sid)`: SIGTERM to every live member of the session, polls every 100 ms for up to 3 s, then SIGKILL to those
  left; `NoSuchProcess` and `NotPermitted` are ignored; answers the count.
- `recover(scope, socket, instance)`: on another system, `Stale` is `RecoveryUnsupported` with the by-hand guidance of
  Recover, the socket kept and nothing signalled. With state, a live `sid` is `AliveNotAnswering`, nothing removed or
  signalled; a dead one is reaped, with one warning naming a count above 0. Then the socket file and `state.json` are
  removed. No state authorizes no signal.
- `PcFailure` gains `RecoveryUnsupported` and `AliveNotAnswering`.
- `record_identity`, `read_state`, `alive`, `reap`, and `recover` have no non-test reader until an action is wired, so
  they are re-exported with the `pc_` prefix, with `InstanceState` `pub` and re-exported as `PcInstanceState`
  (instances.md, System, Visibility).

## Acceptance

- Unit tests over the in-memory host of `epic:running-environments/service-orchestration`, with its scripted pids,
  cmdline, and stat, its recorded signals, its fake clock advanced by `sleep`, and its `os`: the scan picks the
  `process-compose` leader holding the socket argument and skips a process holding it under another name; a first match
  that is not a session leader writes no state and one warning, even with a leader matching later; no match writes no
  state and one warning.
- Unit tests of `alive`: each `SignalError`, and a zombie.
- Unit tests of `reap`: members of the recorded session get SIGTERM; one still present after 3 s gets SIGKILL; a process
  of another session is never signalled; the count is the members first found.
- Unit tests of `recover`: a dead `sid` is reaped and both files are removed; a live `sid` is `AliveNotAnswering` with
  both files kept; an unreadable `state.json` signals nothing and removes both files.
- Unit tests with the in-memory host's `os` set to `"macos"`: `record_identity` scans nothing, writes no state, and
  writes the not-supported warning; `recover` of a `Stale` instance is `RecoveryUnsupported` naming the scope and the
  socket, with the socket kept and no signal sent.
- `cargo dev gate slice` exits 0.

## Out of scope

- Reaping real processes: no test signals another process (`context/standards/testing.md`, What a test never does);
  `supervisor-guidance` exercises it by hand against process-compose 1.122.0.
