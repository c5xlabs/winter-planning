# Fleet client runtime

## System

```text
Blizzard Cargo workspace (root Cargo.toml, Cargo.lock)
  projects/hub-cli       winter-hub    ─┐
  projects/runner-cli    winter-runner ─┴─► projects/fleet-cli-core    fleet-cli-core

  each role:
    main → composition → command tree → concept handlers → narrow client ports
                  └─► role adapters → generated operations and models → core transport
    build.rs → shared build-only generator → OUT_DIR/<role>.rs

  tests/fleet-cli         process comparisons, scripted peers and coverage inventory
  tests/service/hub       Playwright service-hub: real Hub
  tests/service/runner    Playwright service-runner: real Runner against mock Hub
  tests/service/fleet     Playwright service-fleet: real Hub and Runner
  scripts/fleet-cli-check gate entry point
```

`engineering:role-builds`, `decision:monorepo-foundation/project-layout`. Each role package builds its own binary. Keep
the generator source under `projects/fleet-cli-core/codegen/`, compiled into each build script, outside the runtime
library. Core imports neither role. It owns native process I/O, transport, the problem reader, output framing, time
windows, transcript folding and trace export. No daemon, Python runtime, sibling client or launcher dependency.

### Component handoff

```toml
# Example .winterrc
[versions]
hub = "1.2.3"
```

```toml
# $XDG_CACHE_HOME/winter/versions/hub/1.2.3/<target>/component.toml
role = "hub"
version = "1.2.3"
target = "<target>"
handoff = 1
executable = "winter-hub"
```

Package one directory per `(role, exact version, launcher target)`: substitute the selected values in both paths and
manifest, ship the executable with execute permission beside the manifest. Runner uses `runner` and `winter-runner`.
Version is the packaged role's release version. The launcher owns pin selection, validation and exec. Installation
populates the selected cache directory before dispatch. Neither role installs on dispatch.

```text
Invocation { role: compiled role, usage_prefix: OsString, tail: Vec<OsString>, cwd: Path, env: native key/value pairs,
             stdin, stdout, stderr, terminal capabilities }
usage_prefix = WINTER_INVOKED_AS if nonempty, otherwise "winter-<role>"
parse(tree, tail) → Help | Version | Parsed(leaf, inputs) | Usage
run(invocation) → exit status
```

The launcher replaces only `WINTER_INVOKED_AS` with `winter <role>`. At startup each binary reads it once and removes it
from the process environment before capturing `Invocation.env` or starting children. Use `usage_prefix` only in
top-level help, nested help and usage errors. The compiled role determines command selection, identity and `--version`.

Both entry points consume argv after argv[0] without splitting, stripping another role or interpreting shell syntax.
Keep native path bytes. Bare role and `--help` print help; role `--version` prints identity and version. All three exit
0 on stdout before configuration, session access, tracing or network I/O. Preserve inherited descriptors and signal
handling through exec.

## Domain

```text
CommandId = (role, registered path)
Leaf<A> = { id, grammar → A, visibility, aliases, authority, handle(A, ports, output) → Result<Exit, Failure> }
Input<T> = Absent | Supplied(value: T, source: Argument | Environment | Default)
Authority = Hub | Host | HostRecord | SelectedRunner | Worker(requires_lease: bool) | LocalRefusal
HubTarget = { base, session_key, tenant?, project? }
HostTarget = { endpoint: Unix(socket) | Http(base), selector?, resolved_id?: per-invocation }
WorkerTarget = { scoped_base, lease_id?, lease_token? }
```

`product:role-boundaries`. Each concept registers its subtree once in its role's composition root. Merge shared groups
by path; reject duplicate leaves, shadowing aliases and incompatible group definitions. Derive parsing, help and
completion from this tree. Attach visibility and warnings to the spelling, share the handler. Authority comes from the
selected command branch, never from the presence of credentials. A worker branch cannot acquire a host or Hub client.

Resolve inputs once using [selection precedence](commands.md#interfaces). Keep origin through conflict checks. An empty
tenant environment value is absent. Directory-only live branches use only the socket. `Host` skips discovery. Apply
[runner selection](commands.md#runner-selection) for `HostRecord` (token replacement or retirement under
`/api/host/runners/{runner_id}`) and `SelectedRunner` (served runner). Bind the result to its authority, host and
invocation alone. For workers require the injected URL and, for lease operations, the lease ID; missing identity follows
the command's failure policy.

```text
SessionReader.lookup(base.rstrip('/')) → optional secret
SessionWriter.save(key, secret) | remove(key) → Result<(), LocalError>    # login/logout only
```

Use the existing `blizzard/sessions.json` under Linux `$XDG_CONFIG_HOME` (default `~/.config`) or macOS
`~/Library/Application Support`. Read a JSON object of URL → token strings, strip trailing slashes on keys, ignore
non-string values. Missing, unreadable or malformed data gives no session. Preserve unrelated entries on update,
directory `0700`, file `0600`; remove the file on last deletion. Never send a saved bearer on token exchange.

## Interfaces

### Generated API

```text
Input(role)  = openapi/{role}.openapi.json                  # OpenAPI 3.1, local references
OperationKey = (role, uppercase method, absolute path template)
Operation<P,Q,B,S> { key, operationId, path: P, query: Q, body: B, success: S, refusals by status/media }
Field<T>     = Missing | Null | Value(T)                     # only states allowed by the field schema
Body         = None | Json(value) | Document(media_type, bytes)
Request      = { method, encoded target, headers, body, timeout }
Transport.send(Request) → Response(status, headers, byte stream) | TransportError
Client.call(operation, scoped target, policy) → Result<Answer<S>, Failure>
Answer<S>    = Accepted | Decoded { value: S, raw: ordered JSON } | Stream(reader) | Document(bytes)
```

Generate each bound operation's request builder, success decoder and reachable model graph from that role's input. Keep
the role's binding list next to its adapter. Associate a command branch with ordered operation keys, including
discovery, conditional reads, alternate routes and pagination. A key can serve several commands. Join by method and
template; record `operationId` for drift diagnostics. Neither a new schema nor a new route registers a CLI command. The
input path is a build setting, not a runtime switch (`decision:monorepo-foundation/openapi-projects`).

Track the document, bindings and generator as build inputs. Resolve local references and path-level parameters, apply
operation overrides, and preserve requiredness, nullability, arrays, maps, unions, constraints, wire names, status and
media alternatives. Deterministic output, no download or timestamp. Fail generation on missing or ambiguous operations,
unresolved references or unsupported bound schema shapes; never silently substitute untyped JSON. An unconstrained
schema permits any JSON. Put documented content-type or older-wire exceptions in named, operation-specific adapters with
fixtures. Do not patch generated code.

Role adapters bind targets and [request policy](commands.md#request-construction). Substitute encoded path segments
once, never by interpolating a URL supplied as an ID. Host paths begin `/api/`; selected runner paths begin
`/runners/{runner_id}/api/`. For a worker bind the entire `/runners/{runner_id}` prefix to the injected base and append
only `/api/...`. Browser authorization is an external navigation, not a transport send. Trace export uses its own
destination and header policy. Disable redirects and implicit retries in the transport.

### Handler ports

```text
concept read/write ports   typed inputs → typed Answer or Failure
Clock                      now, local zone, sleep
Console                    read line, read bytes, prompt, write(stream, bytes), flush
Files                      read(path), write(path, bytes, mode), remove(path)
Browser / Callback         open URL / receive loopback reply under deadline
Child                      run(native argv, cwd, env, inherited terminal) → child status
Trace                      request headers, finish(exit)
```

The role root constructs concrete adapters per invocation. Inject only the operations the handler consumes. Keep
browser, callback, randomness, timers and child execution replaceable at the root. Handlers own request order and
projections; only adapters use the HTTP transport. No command re-parses process arguments, reads global environment,
reimplements daemon rules or exits the process. Add an operation through the binding list and its concept port; a new
formatting mode does not change the client.

### Result boundary

```text
Failure = Usage(safe input, reason) | Local(action, reason) | Transport(operation, safe peer, reason)
        | Refusal(operation, Problem) | Decode(operation, safe peer, invalid JSON | error count)
        | Interrupted(operation, continuation?) | Declined
Problem = { status, type?, legacy_code?, title?, message?, typed extensions }
Exit    = Success | Operational | Usage | Child(status)
Output  = Text(lines) | Json(ordered value) | Record(value) | Raw(bytes) | Document(bytes)
```

One problem reader handles both roles. Status and media type select the response schema. Classify non-success before
decoding success and dispatch refusals by [refusal precedence](commands.md#refusal-precedence). Preserve the initial
failure if a diagnostic lookup fails. Keep secrets, request bodies, raw invalid replies, URL credentials and query
strings out of error rendering.

Decode JSON against the operation model once at the adapter boundary. Preserve unknown properties and open vocabulary
strings; require a safe unknown branch for decisions. Closed vocabularies stay closed. Project text from typed data,
JSON from the paired original values, never from a default-filled model. `Accepted` applies only where no result body is
consumed. Frame records incrementally and flush before reading further. Send raw and document bytes without a second
encoding pass. Use [results and exits](commands.md#results-and-exits) for stream and newline rules.

The root renders unhandled failures once (usage 2, others 1), finishes tracing and returns the status. A handler can
consume a refusal for a specified structured result, emit a warning for an independent omitted detail, or apply the
heartbeat/session-end soft failure policy. Takeover forwards child status only after successful cleanup.

## Flows

```text
hub status [--project P]
  GET /api/chunks?limit=1000  (+ project when supplied)
  repeat with the same filters and cursor=next_cursor until null; pair raw and typed rows in page order
  GET /api/runners            (no project)
  GET /api/questions          (+ project when supplied)
  GET /api/spend?since=1970-01-01T00:00:00%2B00:00  (+ project when supplied)
  → ordered {chunks: rows, runners: registry object, questions: array, spend: object} or text
  any required read fails → stop without a partial success

runner start [--runner NAME] [--by ACTOR]
  GET /api/host/runners → select served ID or stop
  PATCH /runners/{runner_id}/api/runner  {"paused":false,"by":ACTOR}  (default "operator")
  → runner NAME is no longer locally paused
  if hub_paused → note with Hub resume command, or Hub runner list when returned ID is null
  lost reply → operational failure; no second PATCH, Hub request, process launch or store access
```
