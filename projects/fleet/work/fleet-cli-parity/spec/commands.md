# Fleet command contract

## System

| Caller                          | Target                                           | Credentials                                               | Request timeout                                                     |
| ------------------------------- | ------------------------------------------------ | --------------------------------------------------------- | ------------------------------------------------------------------- |
| `winter hub`                    | Selected Hub over HTTP(S)                        | Session for that Hub, if present                          | 15 s; credential check 75 s; trace replay and egress backfill 600 s |
| `winter runner` operator        | Running host over HTTP on its Unix socket or TCP | Host access, never a worker token inferred from a session | 5 s; trace replay 600 s                                             |
| `winter runner` assigned worker | Injected runner URL, already scoped to a runner  | Injected lease token                                      | GET 30 s; POST 5 s                                                  |

`product:existing-callers`: the launcher consumes the role name and passes the rest of the invocation to `winter-hub` or
`winter-runner`. Preserve argv boundaries, cwd, stdin, stdout, stderr and terminal signals. The
[component handoff](runtime.md#component-handoff) carries the same tail as direct invocation and defines how the
launcher and binary handle `WINTER_INVOKED_AS`. Preserve all other environment entries. A bare role prints help. No
invocation opens a daemon database, starts a service or invokes a second implementation.

## Interfaces

```text
winter hub    <command> [arguments and options]
winter runner <command> [arguments and options]
```

Each command's synopsis is the accepted grammar. Uppercase names are values, brackets mark optional inputs and `...`
repeats the preceding argument or option with its value. Keep repeated values in input order. Options belong to the
leaf, not the launcher. `--help` is local at every level. Hidden aliases accept the target's arguments but do not appear
in help or completion.

Interleave leaf options and operands until `--`. Repeated scalar options use the last value; opposing boolean forms also
use the last occurrence. A required variadic argument consumes one or more values. A legacy option expressly accepted in
a leaf's notes but absent from its synopsis stays hidden from help. `--body-file -` reads all stdin as text; an
unreadable named body file exits 1. Destructive confirmations default to no and still prompt in JSON mode unless `--yes`
bypasses them.

| Selection        | Resolution                                                                                                                                                                                                                                                        |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hub              | `--hub-url` → `BZ_HUB_URL` → `http://127.0.0.1:8421`. Strip trailing slashes for session lookup. Never use another origin's bearer.                                                                                                                               |
| Tenant           | Only on leaves accepting `--tenant`: explicit ID → `BZ_HUB_TENANT` → omit `X-Blizzard-Tenant`. The Hub can infer a sole membership.                                                                                                                               |
| Project          | Where accepted, pass an ID or slug. A list without a project spans the tenant. For a project-specific create without a selector, require a unique project unless the command infers one from its inputs. Never choose the first of several.                       |
| Runner transport | Explicit option outranks environment, then default. `--dir` / `BZ_RUNNER_DIR` / cwd select `host.sock` in that directory. `--runner-url` / `BZ_RUNNER_URL` select TCP. Two explicit selectors conflict; equal environment ranks choose the directory.             |
| Runner identity  | Choose [runner selection](#runner-selection) by command branch before discovery.                                                                                                                                                                                  |
| Worker           | Use `BLIZZARD_RUNNER_URL` without appending another runner prefix. Use `BLIZZARD_LEASE_ID` on lease routes and `X-Blizzard-Lease-Token` from nonempty `BLIZZARD_LEASE_TOKEN`. A missing token does not prevent the request. Never read a Hub login as a fallback. |

### Runner selection

Host-wide calls skip runner discovery. Prompt operations resolve the configured runner from DIRECTORY to choose a
workspace, as specified in [settings](../../rust-runner-cli/settings/spec.md).

For the branches below, read `items` from `GET /api/host/runners`. Match `--runner` against name or ID once per record.
Where omission is allowed, consider all records. Require exactly one match; on zero or several, report the command's
choices with names and IDs. Never filter by `served` before matching.

| Branch                                      | Candidates                                   | After matching                                                                                                     |
| ------------------------------------------- | -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `token set`                                 | All records                                  | Reject a missing ID. PUT the token through the host even if halted.                                                |
| `retire`                                    | Only records with an ID; `--runner` required | POST retirement through the host even if halted.                                                                   |
| `/runners/{runner_id}/api/…` operator calls | All records                                  | Require `served`, regardless of Hub pause. Otherwise report starting or the halted reasons before any scoped call. |

### Request construction

- Join the base without its trailing slash to the indicated path. Encode query values, including `+` in UTC offsets.
  Keep the distinction between no body, an empty JSON object and an explicit null field. JSON bodies use
  `application/json`. Do not send output controls such as `--json` to the service.
- A list's `--project` sets query `project` where offered. In an optional nested route encode the explicit selector as
  one path segment; absent selectors use the unnested route unless the command resolves the project first.
- Hub: send `Authorization: Bearer TOKEN` when the selected session exists. Send decimal `If-Match` without quotes where
  a revision applies. A deprecated `--by ACTOR` warns on stderr and adds no actor to the body.
- Add `X-Blizzard-Door: cli` on Hub tenant creation, settings and admin settings PATCH, and configuration writes for
  projects, repositories, work sources, forges, credentials, secrets, urgencies, scopes, routines and cadences. This
  includes ordering, links and scope membership. Exclude credential checks and manual runs.
- For the live branch of runner `add`, `retire`, `token set` and `tick`, require `GET /api/health` → 200 over the
  selected socket. A failed probe ends the command.

### Trace side effects

| Context  | Trace and destination                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Worker   | Only a valid sampled W3C `BLIZZARD_TRACEPARENT` with a runner URL opens a child span. Never read `TRACEPARENT`. Skip heartbeat. Send to `{BLIZZARD_RUNNER_URL}/v1/traces` with the lease token when present. Cap the send at `BLIZZARD_TRACE_SEND_CAP_MS` positive integer milliseconds, default 100.                                                                                                                 |
| Operator | Suppress when either worker URL or worker parent is nonempty, `OTEL_TRACES_EXPORTER=none` or `OTEL_SDK_DISABLED=true`. Otherwise open a root span when `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` (literal) or `OTEL_EXPORTER_OTLP_ENDPOINT` (append `/v1/traces`) is configured, in that order. Use `OTEL_EXPORTER_OTLP_TRACES_HEADERS` or `OTEL_EXPORTER_OTLP_HEADERS`, never the session bearer. Cap the send at 500 ms. |

Use one span per traced invocation. Name it from the role and command names only. Inject that span's `traceparent` on
service calls. Finish with the exit code and POST OTLP/HTTP JSON once, including on failure. Use hex IDs, string epoch
nanoseconds, internal kind, error status on nonzero exit, scope `blizzard.cli` version `1`, default service
`blizzard-cli` and attributes `blizzard.cli.command`, `process.exit.code` and, for workers when present,
`blizzard.chunk.id` and `blizzard.lease.id` from `BLIZZARD_CHUNK_ID` and `BLIZZARD_LEASE_ID`. Export failure does not
change command success; `BLIZZARD_TRACE_DEBUG` enables diagnostics. For operator spans resolve `service.name` from
`OTEL_SERVICE_NAME`, then `service.name` in `OTEL_RESOURCE_ATTRIBUTES`, then the default.

### Results and exits

`product:agent-results`: send each command's result to stdout and diagnostics to stderr except for explicitly structured
errors. Text and JSON results end with a newline unless the command returns raw content or a serialized document.
`--json` emits the specified value directly, including nulls and unknown fields, without a success wrapper. NDJSON emits
one record per line. An empty list is a result, not a missing resource.

Hub JSON defaults to one line, escaping non-ASCII and adding one space after each separator comma and colon. Only 2xx is
success unless a command handles a specific refusal. Do not follow redirects. For Hub chunk promote, demote, pause,
resume, detach, depend, release-dependency, requeue, stop, done, delete and question answer, text confirmation depends
only on acceptance; JSON requires a readable typed response.

| Outcome                                                                        | Process result                                                                                                          |
| ------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| Successful read, accepted write or explicit no-op                              | Exit 0. Report the state actually returned; acceptance does not mean asynchronous work finished.                        |
| Invalid grammar, missing argument, invalid typed value or incompatible options | Exit 2 with usage and the offending input. Do not send the mutation.                                                    |
| Refusal, bad response, unreachable endpoint or declined confirmation           | Exit 1 unless the leaf defines a different outcome. Never echo secrets.                                                 |
| Lost response after a write                                                    | Report the failure without replaying the request, changing the target or assuming the write rolled back.                |
| Stream interrupted                                                             | Keep emitted records, report the failure and any returned continuation. Never restart from the beginning automatically. |

### Refusal precedence

Problem names denote `urn:blizzard:problem:NAME`. Read string `detail`, object `detail.message`, or validation entries
as `last(loc): msg` joined by a semicolon and space. Fall back to `title`, then operation and status for display only.
Under `decision:fleet-cli-parity/refusal-identity`, match `type` or, only if absent, legacy `detail.code` (in
parentheses below). An unknown type suppresses even a recognized legacy code. Without a recognized discriminator, show
the refusal without inferring a cause, recovery hint or follow-up request from status or prose.

For an unreadable typed success report the operation, socket or URL origin without userinfo, and only `invalid JSON` or
the validation error count. Runner diagnostics add `restart it on this build`. Under `decision:reference-crashes`, an
unexpected missing required result (including a moved ID absent from returned order) fails with exit 1 rather than
inventing success. Omit only independent optional detail, with a diagnostic.

| Hub refusal                                                                         | Handling before command-specific errors                                                                                                                                                  |
| ----------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tenant-required` (`tenant_required`), or `tenant-not-found` with a selected tenant | Fetch `GET /api/me` without the tenant header. Show `tenants` as ID, name and role under the refusal. Keep the headline if the list cannot be decoded. Never retry the original request. |
| `tenant-not-found` without a selector                                               | Show the refusal without looking up choices.                                                                                                                                             |
| `project-required` (`project_required`)                                             | List the supplied project choices and require `--project`.                                                                                                                               |
| `flag-off` (`flag_off`)                                                             | Show the message or `not available yet: its flag is off`.                                                                                                                                |

For otherwise unhandled Hub `authentication-required`, `authentication-revoked` or `authentication-unresolved`, point to
`winter hub login`. A forbidden operation is not an invitation to switch identity. Worker errors name the verb, failure
and reason.

### Transcript output

JSON retains the wire turns. For text, separate fields with two spaces. List segments in response order as
`ID  NODE  epoch E  generation G  turns START-END  final|open  [truncated  ]N bytes  HARNESS  RECEIVED_AT`, using `-`
for missing harness or `no transcript segments` for an empty list. Start a detail with ID, state and optional
`truncated`, then `no turns` if empty.

- Within each turn list, index the first non-patch tool call per `tool_use_id`. Fold matching `output_patch` results
  onto it, replacing output and OR-ing truncation. Append sidechain turns by `parent_tool_use_id` only if that call has
  no sidechain or the same agent. Leave unmatched rows in place.
- Print timestamp (`—` if absent), kind and for tools the name and input (JSON object or unparsed text, first 300
  characters then `…` if longer). Indent content two spaces per level. Show `running…` for missing output, `redacted`
  for hidden thinking, `⋯ output truncated` and `⋯ truncated` where flagged. Label sidechains by agent type, ID or
  `subagent`, append `· unlinked` when applicable and recurse beneath the label.

### Time windows

Accept a local date at midnight or local date and time to seconds separated by `T` or space, and zoned RFC 3339
instants. Serialize UTC with `+00:00`. For either role's trace replay reject `until <= since` or future `until` before
discovery (exit 1). Null maximum means one window; a maximum below one second fails. For a failed window, report its
one-based index, count, any partial totals from the refusal and `--since` in local `YYYY-MM-DDTHH:MM:SS`. Emit no final
totals on failure. JSON suppresses window progress.

## Flows

`product:role-boundaries` — use separate operator and worker processes. The fixture graph resumes the asking session,
declares a text output and routes a passing judgement to `done`. Bound each wait and stop on a failed handoff.

```sh
# Operator: confirm the project, submit one batch and admit it to the ready queue.
winter hub project get "$PROJECT" --tenant "$TENANT" --hub-url "$HUB_URL" --json
winter hub chunk ingest "$POINTER" --project "$PROJECT" --tenant "$TENANT" --hub-url "$HUB_URL" --json
# CHUNK = ingest.chunk_id
winter hub chunk promote "$CHUNK" --tenant "$TENANT" --hub-url "$HUB_URL"

# Let Runner claim the route. Hold the worker before its first call.
winter hub chunk get "$CHUNK" --tenant "$TENANT" --hub-url "$HUB_URL" --json
# Require chunk_id = CHUNK, status = running and route.runner_id = the assigned runner's ID.

# Assigned worker: use the injected endpoint and identity; exit after asking.
winter runner work-items "$CHUNK"
winter runner chunk notes
winter runner ask "Which branch should receive this change?" --options "main|release"

# Operator: wait for waiting_on_human on CHUNK. Match the printed QUESTION id to its open question.
winter hub chunk get "$CHUNK" --tenant "$TENANT" --hub-url "$HUB_URL" --json
winter hub question list --project "$PROJECT" --tenant "$TENANT" --hub-url "$HUB_URL" --json
winter hub question answer "$QUESTION" main --tenant "$TENANT" --hub-url "$HUB_URL"

# Resumed worker: read the answer before submitting declared outputs.
winter runner chunk asks
# Require main for QUESTION. Use the resumed invocation's injected lease.
winter runner artifact create --name "$OUTPUT" < "$OUTPUT_FILE"
winter runner artifact staged --content
# Check OUTPUT's name and text, then report the worker's exit.
winter runner session-end
# Observe Runner acknowledge POST /api/leases/{lease_id}/session-end with recorded=true and that lease_id.
# On refusal the hook writes a skip diagnostic to stderr and exits 0. Stop the check at the missing acknowledgement.

# After worker exit, let Runner submit the judged result. Operator: wait for Hub to accept the transition.
winter hub chunk get "$CHUNK" --tenant "$TENANT" --hub-url "$HUB_URL" --json
# Require status=done, the terminal transition in history, OUTPUT in artifacts with matching text,
# and QUESTION answered and delivered. Manual chunk done would bypass this proof.
```

## Data

| Scope  | Client operations | Excluded operations                                                                                                                                                                                                                                                  |
| ------ | ----------------: | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hub    |               195 | `host`, `init`, `migrate`, `config check-forges`, `config import-legacy`, `secret rotate-key`                                                                                                                                                                        |
| Runner |                60 | `host`, `init`, `migrate`, `ingest`, `store reset`, `transcript backfill`, `transcript reship`, `prompt list`, `prompt get`, `prompt diff`, `prompt status`, `harness status`, `external-usage probe`, `opencode attend`, `opencode compatibility`, `opencode drive` |

Count each registered command path once, including deprecated leaves. Hidden `show` and `read` spellings belong to their
`get` command (23 Hub and six Runner groups). Hide `hub chunk pm`, `runner pm-items` and `runner attach` from help, but
warn on stderr before delegating. `hub settings unset` is a compatibility refusal, never a store operation. A mixed
command owns only its live branch. A probe for a stopped store or an incidental heartbeat from a harness does not make
the enclosing tool a Fleet client.

`show` and `read` resolve to the same handler and grammar as `get` in exactly these groups:

```text
hub:    admin settings, backlog, cadence, chunk, chunk transcript, credential, finding, flow, forge,
        garden-proposal, graph, project, queue, repo, routine, run, runner, runner-host, scope, secret,
        settings, source, urgency
runner: artifact, finding, settings, subscription, transcript, workspace
```

`hub chunk pm` targets `hub chunk work-items`, `runner pm-items` targets `runner work-items` and `runner attach` targets
`runner artifact create`. Parse the registered spelling's own inputs before delegation. Keep the public
`runner prompt install` and `runner prompt clear` without `prompt get`, `show` or `read`.
