# Observation and logs

The tmux provider's `status` and `logs`, its health probes and declared ports, and the capture writer that persists a
file-mode service's output. Sessions, ownership, target resolution, and the environments `B`, `S`, and `R` are
[sessions-and-launch.md](./sessions-and-launch.md); the merged document, the `--wait` poll, and the rendering of log
records are
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md).
Reference locations are paths under `src/` of the `winter-service-tmux` repository at `30b8ce1`; `hooks/` and
`workflow/` paths are from its root. Message wording is the binary's own (`decision:functional-parity`). Every failure
is a `ProviderFailure` with exit `1`. runtime.md is
[runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md), Interrupts and signals;
command-registration.md
[command-registration.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-registration.md);
value-lookups.md [value-lookups.md](../../../../delivered/running-environments/scope-environment/spec/value-lookups.md),
The child. repository-layout.md is
[repository-layout.md](../../../../delivered/parallel-workspaces/component-runtime/spec/repository-layout.md).

## Domain

```rust
// crates/core/src/services/tmux/status.rs — product:tmux-observation
pub(crate) const PROBE_TIMEOUT: Duration = Duration::from_secs(5);   // url and cmd, when health.timeout is absent
pub(crate) const LOG_PROBE_TAIL: u64 = 65_536;                       // bytes of a file-mode log a log probe reads

// crates/core/src/services/tmux/logs.rs — product:tmux-observation, engineering:tmux-capture-boundaries
pub(crate) const FOLLOW_TICK: Duration = Duration::from_millis(250);

pub(crate) enum LogSource { File, Pane, None }              // the Capture modes row of a service

// crates/core/src/services/host.rs — ProviderHost gains, for the url probe, with its two types declared there.
// The library opens no socket (repository-layout.md, Library rules), so the request is the binary's: the `HttpGet`
// port below, implemented in crates/cli/src/http.rs with the blocking client of `reqwest` 0.13, which the trace
// exporter already links, over rustls with the platform verifier. process::Invocation gains `http: &'a dyn HttpGet`
// beside `tracer`; `run` hands it to the OS host it builds for Context.host (provider-contract.md, Provider set), whose
// http_get delegates to it. Context.host stays the one host every command and provider reaches. main.rs passes the
// binary's port; an in-memory invocation passes one of its own. The in-memory ProviderHost of the unit tests answers
// http_get with the status or HttpError its test set for that URL, HttpError::Connect for any other, and records
// each call's URL, timeout, and Proxies. The binary's client is built with `.no_proxy()`, so it reads no proxy
// variable of the process environment and applies the Proxies it is handed alone.
pub trait HttpGet: Sync {
    fn get(&self, url: &str, timeout: Duration, proxies: &Proxies) -> Result<u16, HttpError>;   // final status
}
fn http_get(&self, url: &str, timeout: Duration, proxies: &Proxies) -> Result<u16, HttpError>;   // final status
// HttpGet, Proxies, and HttpError are pub and re-exported by name from lib.rs, for the binary's port.
pub struct Proxies { pub by_scheme: Vec<(String, String)>, pub no_proxy: Option<String> }
pub enum HttpError { Scheme, Connect(String), Tls(String), Timeout, TooManyRedirects }

// crates/core/src/commands/service/tmux_log_writer.rs — hidden: true (command-registration.md)
pub(crate) struct WriterArgs { pub log_file: PathBuf, pub rotate_size: i64, pub max_rotations: i64 }
// The writer's file port: OsLogFiles in crates/core/src/files.rs, the one library file naming std::fs; a unit test
// substitutes an in-memory one. stdin and stdout are the command's (runtime.md, What a command receives); the clock
// is the `now` of Context's `host`, OffsetDateTime::now_utc under the OS host, a fixed sequence in a test.
pub(crate) trait LogFiles {
    fn create_dir_all(&self, path: &Path) -> io::Result<()>;
    fn len(&self, path: &Path) -> io::Result<Option<u64>>;                     // None: no such file
    fn open_append(&self, path: &Path) -> io::Result<Box<dyn Write>>;          // created when absent
    fn rename(&self, from: &Path, to: &Path) -> io::Result<()>;
    fn remove(&self, path: &Path) -> io::Result<()>;                           // NotFound is Ok
}
pub(crate) fn run_writer(args: &WriterArgs, files: &dyn LogFiles, input: &mut dyn BufRead, echo: &mut dyn Write,
                         now: &dyn Fn() -> OffsetDateTime) -> io::Result<()>;
```

The tests of `crates/cli/src/http.rs` are the only tests that open a socket beyond the `Collector` and `RefusedEndpoint`
of `context/standards/testing.md` of `winter-workspace`, The trace collector, and the only ones beside `trace.rs`'s
fixtures that read the environment they were started with: a listener of the test's own on 127.0.0.1 that answers
redirects, with the client side of the connections the subject makes to it; and a fixture, the test's own executable
started with `HTTP_PROXY` set, which shows the client reads no proxy variable of its process. Those unit tests also use
`Collector` and `RefusedEndpoint` of the support package, an exception to testing.md, Tiers, and the listener is an
exception to the socket sentence of `winter-workspace`'s `AGENTS.md`, Standing rules. Each file lists its exception;
testing.md lists both beside its own exceptions.

The hidden node overtakes two passages of the frozen
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md): the tree
gains `service tmux-log-writer` (hidden), and the counts line reads one more node, one more leaf registration and
distinct leaf command, and one more hidden command, on top of what provider-contract.md, System, removes.

## Interfaces

### Status

```text
# product:tmux-observation, product:truthful-service-readiness
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:799-888,963-1070; service_orchestrator/cli.py:65-136
status(target, env)            env is the Observe computation: command entries masked, no lookup runs
 1  load; session name; Target resolution (none matched -> failure)
 2  sessions -> Ownership; Owned -> panes
 3  R for each selected service with a non-empty [env] or a url or cmd probe; S for declared port expressions
 4  each selected service with a non-empty [env]: its mapping resolved over R as Launch preflight, step 4, does;
    any missing reference -> failure for the call
 5  per selected service, in declaration order, one ServiceStatus:
      name      the service
      state     Owned, pane present     running when the pane process has a child, else stopped
                Owned, pane missing     stopped
                Absent                  stopped
                Foreign                 stopped: this workspace's service cannot run under a name another holds
                Unmarked                unknown
      health    no probe -> unknown; Unmarked -> unknown; state not running -> unhealthy; else the probe's result
      ports     Ports, below
      handle    "<session>:<w>.<p>" when Owned and the pane is present, else null
      log_path  "<scope root>/.winter/logs/<name>.log" when captured (service-declarations.md, Derived values),
                whether or not the file exists, else null
      since     null: tmux records no start time for the service process
 6  EnvStatus { env: <scope>, session: <name>, port_base, services }
      port_base  feature scope: WINTER_PORT_BASE of S; workspace: WINTER_WORKSPACE_PORT_BASE of S; null when absent
                 or not a decimal integer
warnings, one line each on stderr: Foreign names the session and its owner; Unmarked names the session and that
ownership is unproven; an Owned session missing panes names each `<service>@<w>.<p>` and that
`winter service down <scope>` then `up` rebuilds it (product:tmux-owned-recovery)
failures: tmux missing, a sessions or panes call failing, a ProcessError from the Process table
(stop-and-recovery.md), a source script failing, an unresolved mapping, and a log probe's capture failing each fail
the call, naming the service where there is one; the call then contributes nothing to the merged document
interrupts: status defers (runtime.md); every probe and source call passes call.interrupts with Group::Shared, so
a pending interrupt kills the running child; the provider then returns at once and the dispatch ends the invocation
```

Registered deviation, `decision:running-environments/provider-tmux/recovery-identity`: the reference reports any session
of the name as this workspace's, so a same-named session of another workspace made this workspace's services read
`running` (`service_orchestrator/modules/orchestrate/orchestrator_service.py:831-849`).

### Health probes

```text
# product:tmux-observation; reference: service_orchestrator/modules/orchestrate/internal/subprocess_health_checker.py
probe env   R with the service's resolved [env] mapping laid over, for url and cmd
url         target with each reference replaced from the probe env; any reference missing -> unhealthy
            one call.host.http_get, http and https only, the platform trust store; timeout
            health.timeout or 5 s for the whole request; up to 10 redirects (301, 302, 303, 307, 308) followed;
            proxies from call.snapshot as urllib.request.getproxies_environment reads them: every <scheme>_proxy
            name in either case, the lowercase one winning when both are set, and no_proxy (NO_PROXY) likewise;
            an empty lowercase value removes the scheme; REQUEST_METHOD set drops an uppercase HTTP_PROXY, as
            urllib does under CGI
            a final 2xx -> healthy; any other status, a connection or TLS error, a timeout, or another scheme ->
            unhealthy (urllib raises on a final 3xx, so `200 <= status < 400` passes only 2xx)
cmd         target with references replaced as for url; then /bin/sh -c <target>, cwd the launch directory,
            env the probe env laid over B, stdin inherited, stdout and stderr discarded, Group::Shared, timeout
            health.timeout or 5 s, which kills the direct child alone, as the reference's subprocess.run does
            exit 0 -> healthy; non-zero, a signal, the timeout, or a start failure -> unhealthy
log         target used verbatim, never interpolated; searched for anywhere in the source text
            source   pane mode: capture of the pane; file mode: the last 65536 bytes of
                     <scope root>/.winter/logs/<name>.log (call.host.file_id for its length, then read_from),
                     UTF-8 decoded with replacement; absent file -> ""
            regex    the fancy-regex crate (backreferences, lookaround, atomic groups), after the Python dialect
                     translation below; a pattern still refused -> unhealthy here and LogProbeRegex at doctor
uptime      the elapsed seconds of each direct child of the pane process (stop-and-recovery.md, Process table);
            the largest; no child, or none readable -> unhealthy; target not an uptime duration -> unhealthy;
            elapsed >= duration -> healthy
            the child is the service command or its capture writer, never the pane shell; a restart reaps and
            relaunches them, so the measure starts again
```

Python dialect translation of a log probe's target, applied once at load of the probe, outside character classes and
escapes (`product:tmux-observation`, "preserve regex meaning"):

| Python `re`                                                   | Here              | Why                                                |
| ------------------------------------------------------------- | ----------------- | -------------------------------------------------- |
| `$` with no `(?m)` in effect                                  | `(?=\n?\z)`       | Python's `$` also matches before a final `"\n"`    |
| `$` under `(?m)`                                              | `$` under `(?m)`  | the same meaning in both                           |
| `\Z`                                                          | `\z`              | end of text in Python; Rust has no `\Z`            |
| `(?P=name)`                                                   | `\k<name>`        | fancy-regex spells a named backreference so        |
| `{,n}`                                                        | `{0,n}`           | Python reads an omitted minimum as 0               |
| `[` inside a class                                            | `\[`              | Rust opens a nested class there                    |
| `&&`, `--`, `~~` inside a class                               | each char escaped | set operations in Rust, literals in Python         |
| `{` that starts no valid quantifier                           | `\{`              | Python reads it as a literal; Rust refuses it      |
| `(?a)`, `(?L)`, `(?u)`, and any construct the crate refuses   | refused           | no equivalent; never compiled with another meaning |
| `\d`, `\w`, `\s`, `\b`, `(?i)`, `(?s)`, `(?x)`, `(?P<name>…)` | unchanged         | Unicode-aware in both by default                   |

### Ports

```text
# product:tmux-observation; reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:68-87,861-888
Literal(n)          n
Expression(offset)  port_base (Status, step 6) + offset; port_base null -> no port
                    in the workspace scope the base is WINTER_WORKSPACE_PORT_BASE, so the expression names a workspace
                    port there, as the reference resolves it
ports               [p] when p is in 1..=65535, else []; no port declared -> []
                    registered deviation, decision:running-environments/provider-tmux/reference-corrections, forced by the contract's ServiceStatus.ports: Vec<u16>:
                    the reference reports any integer (orchestrator_service.py:80-87)
a reported port is the declaration's: Winter neither binds it nor probes it, and does not check it against the
scope's band (product:tmux-observation)
```

### Capture modes

| `log`  | `cmd`    | Launch                            | `log_path` | Backlog                      | Follow                  |
| ------ | -------- | --------------------------------- | ---------- | ---------------------------- | ----------------------- |
| `file` | not `""` | piped through the capture writer  | the file   | file segments, timestamped   | byte offsets            |
| `file` | `""`     | interactive, nothing captured     | null       | the file, which never exists | the same                |
| `pane` | any      | bare; the pane keeps the terminal | null       | visible pane, no timestamps  | re-capture, line counts |

`log = "memory"` never loads ([service-declarations.md](./service-declarations.md), Load faults). `restart` sends the
same line `up` does, the writer included, so a file-mode service keeps its capture across a restart; registered
deviation, `decision:running-environments/provider-tmux/log-mode-support`: the reference relaunched without the writer
(orchestrator_service.py:1122).

### Capture writer

```text
# engineering:tmux-capture-boundaries, decision:rust-replacement; reference: service_orchestrator/logwriter.py
command      winter-workspace service tmux-log-writer <log file> [--rotate-size BYTES] [--max-rotations COUNT]
             hidden: true, omitted from help and completion, dispatched like any command; defaults 10485760 and 5
             reads no configuration, discovers no root, and is started only by a launch line, inside a pane
             a usage error -> exit 2, as any command's
start        create the log file's parent directories; when max_rotations > 0 and the file exists and is
             non-empty, rotate it, so each launch starts a fresh segment; with max_rotations 0 the run appends
per line     stdin read up to and including "\n" (the last line may lack it):
               echo      the line, UTF-8 decoded with replacement, to stdout, flushed: the pane stays live
               entry     "<ts>\t<line without its trailing \n>\n", ts = now in UTC as %Y-%m-%dT%H:%M:%S.<6 digits>Z,
                         UTF-8 encoded
               before    max_rotations > 0, the file holds bytes, and size + entry > rotate size -> close, rotate,
                         reopen
               write     append the entry, flush; size += entry
               after     max_rotations > 0 and size > rotate size -> close, rotate, reopen (one line longer than
                         the limit)
rotate       max_rotations 0 disables rotation: the file is never rotated and grows without bound
             registered deviation, decision:running-environments/provider-tmux/log-mode-support: the reference deleted the file at each
             rotation, keeping no segment (logwriter.py:72-76)
             else: delete <file>.<max>; rename <file>.<n> to <file>.<n+1> for n = max-1 down to 1 when present;
             rename <file> to <file>.1
end          end of input -> close; exit 0
             SIGINT: the writer ends at once, as the reference's does (logwriter.py:208-212); it does not defer,
             so the runtime's handler ends it (runtime.md, Interrupts and signals); every entry is already flushed,
             so nothing written is lost; its exit 1 for the reference's 0 is invisible, the pane shell discarding the
             pipeline's status, and is an artifact of Python under decision:functional-parity
             SIGTERM keeps the default disposition: every entry is written and flushed before the next line
             is read, so nothing is lost; the reference's exit 0 on SIGTERM is a Python artifact
             an echo or write failure (the pane gone, SIGPIPE ignored) -> the file is closed; exit 1
only the file named on its command line and its numbered segments are written or removed
```

### Retention

```text
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:90-113,1136-1159; internal/local_log_repository.py:141-161
when        `up`, after Launch preflight and before the session is created, only while the session is Absent,
            and only when retention_seconds > 0: 0 disables pruning
            registered deviation, decision:running-environments/provider-tmux/log-mode-support: the reference's cutoff of now - 0 pruned
            every rotated segment (orchestrator_service.py:1154-1159)
what        for every declared service of the scope, selected or not: each entry of call.host.list_dir(<scope
            root>/.winter/logs) whose name is "<name>.log." followed by ASCII digits alone, and whose
            call.host.file_id modified < call.host.now() - retention_seconds -> call.host.remove
            a file gone before its stat or deletion is skipped; the active <name>.log is never touched
failure     any other error -> one warning on stderr; up continues
```

### Logs

```text
# product:tmux-observation, product:aggregate-service-logs, engineering:tmux-capture-boundaries
# reference: service_orchestrator/modules/orchestrate/log_service.py, internal/local_log_repository.py, dispatch_service.py:513-562
logs(patterns, options, sink)
 1  load; session name per scope; Target resolution for restart and logs; any pattern selecting nothing -> failure
 2  per (scope, service), declaration order within a scope, the records of its source:
      File    segments oldest first: <file>.<n> for n = 1, 2, … while call.host.is_file, highest first; then <file>;
              each read with call.host.read; an absent <file> (never launched) gives no records and no warning
              a closed segment: every line; the active file: complete lines only, up to its last "\n", whose end
              is the service's follow offset; lines split at "\n", UTF-8 decoded with replacement; empty lines dropped
              a line: text before the first TAB parsed as RFC 3339 -> ts, the text after it -> msg; no TAB, or
              an unparseable ts -> ts none and msg the line
              registered deviation, decision:running-environments/provider-tmux/reference-corrections, forced by the contract's LogRecord.ts: Option<OffsetDateTime>:
              the reference kept the text as a string ts that sorted and filtered (log_service.py:56-65)
      Pane    the session Owned: capture of the pane; its non-empty lines; Tail::Last(n) keeps the last n; ts none
              not Owned, or the capture fails -> one warning on stderr naming the service and its pane; nothing
 3  backlog, without follow: per scope, in scope order, its records sorted stably by ts, records without ts first;
    then kept when since <= ts <= until (a record without ts always kept); then the last n for Tail::Last(n);
    then written to the sink
    with follow: the same over every scope's records at once, then the live loop
 4  live loop, every 250 ms, over every (scope, service) in step 2's order:
      File    call.host.file_id None (absent) -> nothing this tick, no warning
              its len < offset -> offset 0, and one warning on stderr naming the file: rotated or truncated,
              lines written since the last read may be missed; then call.host.read_from(file, offset, 1 MiB), cut
              after its last "\n"; advance by those bytes; the rest is read again next tick, so no tick holds
              more than 1 MiB per service; 1 MiB without a "\n" is passed on as one line, cut there
              each non-empty line as in step 2; since/until applied per line; written
      Pane    capture; the non-empty lines past the count emitted before are written; the count becomes the
              line count of this capture; a capture failure is skipped
    ends when call.interrupts.pending() or the sink answers Closed -> Ok(()); the provider starts no child that
    outlives the call, and no observed service, session, or pane is touched
record      LogRecord { ts, env: <scope>, svc: <service>, msg }; every record is attributed, never invented
interrupts  logs defers (runtime.md); a pending interrupt is seen within one tick
```

Limits, each disclosed by a warning on stderr when it applies; pane follow and workspace-scope logs stay as the
reference has them (`decision:running-environments/provider-tmux/log-mode-support`):

| Limit                                                                                                         | Warning when                                    |
| ------------------------------------------------------------------------------------------------------------- | ----------------------------------------------- |
| Pane records carry no timestamp; time bounds keep them, and under a tail they sort before every file record   | the binary's, provider-contract.md, Logs        |
| Pane capture reads the visible pane only: lines that scrolled off are absent from the backlog and from follow | follow starts with a pane-mode service selected |
| Follow emits lines past a count, so a pane that scrolled or cleared between ticks loses or repeats lines      | follow starts with a pane-mode service selected |
| Lines rotated into `<file>.1` between two ticks are not replayed                                              | an offset reset (step 4)                        |
| Pane output does not survive `down`; file logs do, until Retention deletes rotated segments                   | none; this table and status's null `log_path`   |
