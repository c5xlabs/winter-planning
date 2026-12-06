---
name: supervisor-calls
external: github:paul-gross/winter#484
depends-on:
  - socket-and-lock
  - epic:running-environments/service-orchestration
---

# Supervisor calls, launch, and classification

Adds the `Supervisor` of [instances.md](../spec/instances.md): every call of the Supervisor calls table through the
program port, the presence check, Launch, and Classification (`inspect`). It builds on the Program port and Invocation
of [provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md)
and the `LaunchEnvironment` of
[consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md). Delivers the control
half of `engineering:process-compose-native-control`, the no-Python bullet of `product:process-compose-instances`, and
the stale-versus-malformed distinction of `engineering:process-compose-observation-fidelity`, under
`decision:running-environments/provider-process-compose/reference-corrections`, which makes `Malformed` never `Stale`,
and `decision:running-environments/provider-process-compose/supervisor-compatibility`, which leaves calls without a
timeout of the binary's own.

## Change

- `Supervisor` holds the program port, a `CallEnvironment`, and the diagnostics. Each call is `Program::Argv` with
  `process-compose` found on the child's `PATH`, cwd the workspace root, stdin inherited, `Group::Inherit`, no
  interrupts, no timeout, and stdout and stderr captured.
- The calls are launch, list, update, down, start, stop, restart, and version, each with the argv of the table and
  `-U -u <socket>` on every control call. A call whose row keeps stderr writes each non-blank line without
  `"level":"debug"` as one warning, in order, on success and failure. A non-zero exit of update, down, start, stop, or
  restart is `PcFailure::Call` naming the call.
- `CallEnvironment::Launch(env)` gives the child the snapshot with `env.remove` dropped and `env.env` laid over; `Base`
  gives it the snapshot with `MANAGED_NAMES` removed.
- The presence check is `find_program("process-compose", PATH)`; `None` is `BinaryMissing` with no scope left. A call
  that cannot start is `PcFailure::Start` with the operating system's message.
- Launch creates the socket's directory with mode 0700, runs the launch call, and lists every 100 ms until the instance
  is `Live` or 15 s have passed since the call returned; failure is `PcFailure::Launch` with the headline and the last
  20 lines of `daemon.log` when readable.
- `inspect` answers `Absent` with no call when the socket file is absent; `Stale` on a non-zero list exit; `Live` when
  stdout is `""` or a JSON array of objects each with a `name`, read as `ProcessInfo` with its absent-field defaults;
  `Malformed` otherwise. It creates and writes nothing. `Instance`, `ControlFailure`, and `ProcessInfo` are added in
  `instance.rs`.
- `PcFailure` gains `Call`, `Start`, `BinaryMissing`, and `Launch`; `BinaryMissing` names the installation URL and
  1.122.0.
- `Supervisor`, `presence`, `launch`, and `inspect` have no non-test reader until an action is wired, so they are
  re-exported as `PcSupervisor`, `pc_presence`, `pc_launch`, and `pc_inspect`, with `CallEnvironment`, `Instance`,
  `ControlFailure`, and `ProcessInfo` `pub` and re-exported as `PcCallEnvironment`, `PcInstance`, `PcControlFailure`,
  and `PcProcessInfo` (instances.md, System, Visibility).
- `context/architecture/structure.md` gains the process list among the uses of `serde_json`.

## Acceptance

- Unit tests with a recording program port: each call's argv, cwd, and environment; a stale `WINTER_ENV` in the snapshot
  does not reach a `Base` call, and the launch environment's values reach a `Launch` call.
- Unit tests: stderr `x\n\n{"level":"debug"}\ny` writes warnings `x` and `y`; a list call's stderr writes none.
- Unit tests of `inspect`: no socket file makes no call; exit 1 is `Stale`; `""` is `Live` with no process; an object
  with `pid: null` and no `is_ready` reads pid 0 and `-`; `not json` and `[{"x":1}]` are `Malformed`.
- Unit tests of Launch over the in-memory host of `epic:running-environments/service-orchestration`, whose fake clock
  advances by `sleep`: a list that answers on the third poll succeeds; one that never answers fails after 15 s with the
  tail of `daemon.log`; a failed launch call fails at once.
- A component test in an isolated tree, its snapshot's `PATH` set to the tree's `bin/` alone with `PinnedEnv::set`, so
  no `process-compose` of the host is found: with a stand-in `process-compose` in `bin/` that records its arguments
  under `calls/`, the list call reaches it with `-U -u <socket>`; with no stand-in, the presence check is
  `BinaryMissing`.
- `cargo dev gate slice` exits 0.
