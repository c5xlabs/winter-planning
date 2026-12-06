# Observation and logs

The provider's `status` and `logs`: how supervisor facts map onto the common status document, and how per-service log
files become attributed `LogRecord`s, backlog and follow. `StatusDocument`, `LogOptions`, `LogSink`, the merge, the
binary's own rendering and time filtering, and the dispatch's deferral of interrupts are
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Provider results and Logs; the instance and its classification are [instances.md](./instances.md). Reference locations
are paths under `src/process_compose_orchestrator/` of the `winter-service-process-compose` repository at `7e80304`; the
supervisor is process-compose 1.122.0.

## Interfaces

### Status

```text
# product:process-compose-observation, engineering:process-compose-observation-fidelity
# reference: modules/status/status_service.py:16-72, cli.py:147-161
status(call, target, env):
 1  presence check (instances.md, Supervisor calls)
 2  load(call.files, root, call.diagnostics) (declarations.md); Err -> PcFailure::Declarations
 3  scope := PcScope::of(root, target.scope); socket := socket_path(scope); inspect(scope, socket, sup)
      Absent     -> no process; every declared service is known stopped
      Live       -> the processes
      Stale      -> PcFailure::Unreachable naming the scope and the socket, and saying `winter service up` or
                    `down` recovers it
      Malformed  -> PcFailure::Malformed
 4  one EnvStatus: env and session = the scope name; port_base = Port base
    services, in order: the scope's declared services, then each process of the instance not declared, in list
    order; each kept when <scope>/<name> matches the Target (`<scope>/*` or `<scope>/<service>`) segment-wise as a
    glob
no lock is taken, no file is written, and no directory is created, so a scope whose root is missing reads as Absent
registered deviation, decision:running-environments/provider-process-compose/reference-corrections
(product:process-compose-observation,
engineering:process-compose-observation-fidelity): the reference reports a stale instance as one warning and every
service stopped with exit 0 (status_service.py:31-34), which a wait reads as ready; here the call fails, so the
merged document is marked incomplete and a wait keeps polling (provider-contract.md, Provider results)
```

| Field      | Process present                                                                                          | Declared, no process |
| ---------- | -------------------------------------------------------------------------------------------------------- | -------------------- |
| `name`     | the process name                                                                                         | the declared name    |
| `state`    | `Running` -> `running`; `Completed`, `Error`, `Skipped`, `Disabled` -> `stopped`; any other -> `unknown` | `stopped`            |
| `health`   | `is_ready` `Ready` -> `healthy`; else `has_ready_probe` -> `unhealthy`; else `unknown`                   | `unknown`            |
| `ports`    | Ports, from the declaration; `[]` for a process not declared                                             | Ports                |
| `handle`   | the pid, decimal, when not 0; else null. A stopped process keeps the pid the supervisor last reports     | null                 |
| `log_path` | `<state>/logs/<name>.log`, whether or not the file exists                                                | the same             |
| `since`    | `process_start_time` normalized, else null                                                               | null                 |

```text
# reference: modules/status/health_mapping.py, core/timestamps.py, status_service.py:35-72
Port base     the call's env (LaunchEnvironment.env): WINTER_WORKSPACE_PORT_BASE for `workspace`, WINTER_PORT_BASE
              otherwise, read as a decimal integer; absent or not an integer -> null
Ports         Literal(n) -> [n]; an expression with offset k and a known port base b -> [b + k] when b + k is in
              1..=65535, else []; otherwise []
              registered deviation, decision:running-environments/provider-process-compose/reference-corrections
              (product:process-compose-observation): the reference reports
              b + k whatever its size (status_service.py:66-72); `ServiceStatus.ports` is Vec<u16>
              a port is declared intent: nothing checks that it is bound or free
time          an ISO 8601 date-time as Python's datetime.fromisoformat reads it, the fraction cut or padded to 6
              digits; with no offset it is UTC (core/timestamps.py:12-23); unparseable or a year before 2000 -> none
normalized    a time -> UTC, microseconds, "%Y-%m-%dT%H:%M:%S.%6fZ"; none -> null
health        a probed process that is disabled or stopped is `unhealthy`, never `healthy`
```

### Logs

```rust
// crates/core/src/services/process_compose/logs.rs — engineering:process-compose-observation-fidelity
// One followed file. Identity is what a later read compares to tell an append from a truncation or a replacement.
pub(crate) struct Cursor {
    pub scope: String,
    pub service: String,
    pub path: PathBuf,
    pub offset: u64,                        // bytes consumed: always just after a "\n"
    pub identity: Option<FileIdentity>,     // None while the file is absent
}
// dev and ino from call.host.file_id (provider-contract.md, Domain, FileId).
// first_line: None until a complete line has been read from offset 0; then that line's bytes, "\n" included.
pub(crate) struct FileIdentity { pub dev: u64, pub ino: u64, pub first_line: Option<Vec<u8>> }
pub(crate) fn poll(host: &dyn ProviderHost, cursor: &mut Cursor, max_bytes: usize) -> Vec<String>;   // complete lines
```

```text
# product:process-compose-observation, product:aggregate-service-logs
# reference: cli.py:176-224, modules/logs/log_service.py:32-74, modules/logs/internal/file_log_source.py:12-33
logs(call, patterns, options, sink):
 1  each pattern parsed as restart parses it (lifecycle-and-recovery.md, Restart); a scope segment empty or holding
    *, ?, or [ -> PcFailure::ScopeNotConcrete, before any file is read
    registered deviation, decision:running-environments/provider-process-compose/reference-corrections
    (product:process-compose-feature-limits): the reference drops a pattern
    with a wildcard scope and, when none is concrete, reads the scope from the caller's WINTER_ENV (cli.py:209-215);
    here a wildcard scope is refused and no variable of the caller's environment selects a scope
 2  presence check
 3  load(call.files, root, call.diagnostics); Err -> PcFailure::Declarations
 4  scopes in first-seen order; per scope, services := sorted(declared names of the scope ∪ the stems of the
    entries of host.list_dir(<state>/logs) named *.log for which host.is_file holds), kept when <scope>/<name>
    matches some pattern segment-wise as a glob
 5  Backlog, scope by scope; then, with follow, Follow over every scope's services at once
reads only: no supervisor call, no lock, no file written, no directory created; a missing log directory or file
yields no lines
an io::Error from host.list_dir or host.read_from other than NotFound -> that directory or file yields no lines this
round, and one warning per path names it and the cause; logs goes on
```

```text
# Line; reference: modules/logs/log_entry.py:25-43
bytes       decoded as UTF-8 with each invalid sequence replaced
a JSON object  msg := its "message" when a string, else ""; one trailing "\n", then one trailing "\r", removed
               msg blank -> dropped
               ts := its "time" when a string that reads as a time (Status, time), else None
any other line not blank -> LogRecord { ts: None, msg: the line as read }; blank -> dropped
env, svc    the scope name and the service the file belongs to: every record is attributed by its file
```

```text
# Backlog; reference: log_service.py:32-46
per service   a Cursor { offset: 0, identity: None } polled (poll, 65 536 bytes) until it yields no line: every
              complete line from offset 0, through Line, kept when ts is None or since <= ts <= until
              (both inclusive, absent bounds open); then tail: Last(n) keeps the last n of that service, All keeps all
per scope     the services' records merged by ts, a record with no ts first, a stable sort, so lines of one file
              keep file order among equal times; each written to the sink in that order
the binary then applies its one tail over every provider and its own time filter (provider-contract.md, Logs)
a trailing line with no "\n" yet is not read; it is read once complete
the sink answers Closed -> Ok; nothing more is read
```

```text
# Follow; engineering:process-compose-observation-fidelity, engineering:service-stream-lifecycle
# reference: log_service.py:47-58, file_log_source.py:17-33
cursors     the backlog's cursors, kept: each has its identity and first_line set and its offset where the backlog
            ended; each round re-lists every
            selected scope's log directory, so a service whose file appears later is followed from offset 0
round       for each cursor in (scope first-seen, service sorted) order: poll(cursor, 65 536 bytes); each line through
            Line, kept when ts is None or since <= ts <= until, written to the sink at once; tail is not applied
            a round with no line written -> sleep 250 ms, in slices of at most 100 ms
stop        call.interrupts.pending(), checked every slice and between cursors -> Ok
            the sink answers Closed -> Ok
            nothing else ends follow; no supervised process is touched, and the provider started no process to end
fairness    every selected service of every selected scope is polled each round, and a cursor yields at most 65 536
            bytes per round, beyond the one line that is longer, so no file and no scope holds the others back
registered deviation, decision:running-environments/provider-process-compose/reference-corrections
(product:process-compose-observation): the reference follows the first scope
for ever and never reaches a later one (cli.py:219-223)
```

```text
# poll; product:process-compose-observation
# registered deviation, decision:running-environments/provider-process-compose/reference-corrections
# (product:process-compose-observation): the reference restarts from 0 only when
# the file is shorter than the offset (file_log_source.py:22), so a restart that truncates and rewrites past the
# old offset before the next poll loses or splits lines
id          host.file_id(path): None -> identity None, offset 0, no lines
reset       any of, against identity:
              (id.dev, id.ino) differs from (identity.dev, identity.ino)
              id.len < offset
              identity.first_line is Some(f), and the first len(f) bytes of the file (host.read_from(path, 0,
              len(f))) differ from f
            -> replaced or truncated: offset 0, identity := { id.dev, id.ino, first_line: None }
            no identity yet -> identity := { id.dev, id.ino, first_line: None }, offset as it stands
read        host.read_from(path, offset, max_bytes); a read of max_bytes holding no "\n" is read again from the same
            offset with twice the max until it holds a "\n" or reaches the end of the file, so a line longer than
            max_bytes is read whole, as the reference reads the whole remainder (file_log_source.py:23-33); lines up
            to the last "\n" in what was read are returned and consumed; a trailing part with no "\n" stays unread
            until its terminator arrives
            first_line None and this read started at offset 0 and holds a "\n" -> first_line := the bytes up to and
            including the first "\n"
so an empty file after a truncation sets no first line, the next complete line read from 0 sets it, and every later
round compares against it; a file whose first line never completes is followed by size and inode alone
supported   truncation in place (process-compose 1.122.0 truncates a process's log file when it restarts it,
            keeping the inode) and replacement by a new file at the same path; the provider configures no
            rotation (supervisor-config.md, Process); a restart's earlier output is not kept
            (decision:running-environments/provider-process-compose/supervisor-compatibility)
```
