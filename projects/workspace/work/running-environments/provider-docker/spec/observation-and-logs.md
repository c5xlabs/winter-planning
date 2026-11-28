# Docker observation and logs

What the docker provider's `status` answers, how a container's docker state maps to Winter's state, health, and the
native gate's readiness, and how `logs` reads every selected container. The merge, readiness wait, and log rendering
that consume these results are [provider-contract.md](../../service-orchestration/spec/provider-contract.md), Provider
results, Readiness, and Logs; every docker call's argv is [compose-calls.md](./compose-calls.md), Calls. Reference
locations are paths under `src/` of the `winter-service-docker` repository at `3d3f692`.

## Domain

```rust
// crates/core/src/services/docker.rs — engineering:docker-observation-coverage
// One container of `docker compose ps --all --format json`, as far as this provider reads it.
struct PsContainer {
    service: Option<String>,        // "Service"
    name: Option<String>,           // "Name"
    id: Option<String>,             // "ID"
    state: String,                  // "State"; "" when absent
    health: Option<String>,         // "Health" as a string, or {"Status": string}; None when absent or ""
    published: Vec<u16>,            // "Publishers"[]."PublishedPort": integers > 0, first-seen order, each once
    started_at: Option<String>,     // "StartedAt" when a non-empty string
}
enum PsOutput { Containers(Vec<PsContainer>), Malformed }
fn parse_ps(stdout: &str, diagnostics: &mut Diagnostics<'_>) -> PsOutput;
```

## Interfaces

### State

```text
# product:docker-health-and-logs, product:truthful-service-readiness; reference: compose_ps.py:29-76,
# lifecycle.py:144-161, status.py:237-258
```

| Docker `State`                                    | `Health`              | Status `state` | Status `health` | Native gate |
| ------------------------------------------------- | --------------------- | -------------- | --------------- | ----------- |
| `running`                                         | `healthy`             | `running`      | `healthy`       | ready       |
| `running`                                         | none (no healthcheck) | `running`      | `unknown`       | ready       |
| `running`                                         | `starting`            | `running`      | `unknown`       | not ready   |
| `running`                                         | `unhealthy`           | `running`      | `unhealthy`     | not ready   |
| `exited`, `created`, `dead`, `removing`, `paused` | any                   | `stopped`      | `unknown`       | not ready   |
| `restarting`, anything else                       | any                   | `unknown`      | `unknown`       | not ready   |
| no container for a declared service (absent)      | —                     | `stopped`      | `unknown`       | not ready   |

```text
unprobed    a running container with no healthcheck is health `unknown`: provider-contract.md, Readiness, lets it
            pass `--wait`, and the native gate counts it ready
starting    status reports health `unknown`, so `--wait` passes it; the native gate holds it, and `up` returns only
            after it is healthy or the gate's timeout
absent      a selected declared service with no container holds the native gate (lifecycle.md, Readiness gate)
```

### ps output

```text
# engineering:docker-observation-coverage; reference: compose_ps.py:84-118
parse_ps(stdout)
  trimmed stdout empty                         -> Containers([]): the project has no container
  starts with "[" and parses as a JSON array   -> Containers(its objects), possibly empty, as Compose before 2.21
                                                  prints [] for a project with no container; a non-object item is
                                                  skipped
  otherwise, per non-empty line                -> a JSON object is a container; any other line is skipped, with one
                                                  warning on stderr per call
                                                  no line read as a container -> Malformed
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (product:docker-health-and-logs): the reference reads output it cannot parse as an empty list, so status answered
# every declared service stopped
```

### Status

```text
# product:docker-health-and-logs, product:docker-port-values; reference: status.py:158-265,275-329
status(call, target, env)                   # env: Observe; target <scope>/* or <scope>/<service>
  load -> ConfigFault: configuration.md, Load failure
  compose_scope: Empty                      -> Ok(StatusDocument { envs: [EnvStatus { env: <scope>, session: None,
                                                  port_base: None, services: [] }] }), as the reference
                                                  (status.py:182-187)
  compose_scope: NoPrefix | NoComposeFile | ComposeFileMissing
                                            -> Err exit 1, naming which
  ownership check (compose-calls.md, Ownership): Foreign -> Err exit 1; no service is reported
  status call exit != 0, or not started     -> Err with its code (compose-calls.md, Call results)
  parse_ps: Malformed                       -> Err exit 1: compose ps output could not be read
  parse_ps: Containers(c)                   -> Ok(document)
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (product:docker-health-and-logs, engineering:docker-native-control): the reference ignores the ps exit code and
# answers every declared service stopped, exit 0, when the daemon or compose fails; it answers an empty document, exit
# 0, on NoPrefix or NoComposeFile (status.py:175-187,206-214). Here each is a failed observation, so the dispatch
# reports it and the merged document is known to be incomplete
document
  StatusDocument { envs: [EnvStatus { env: <scope>, session: None, port_base, services }] }
  port_base       WINTER_PORT_BASE of env.env, or WINTER_WORKSPACE_PORT_BASE for the workspace scope, as an integer;
                  None when absent or not an integer
  services        services(kind) in declaration order, then each Service of c that is not declared, in first-seen
                  order; kept when the target's service segment is absent or matches the name as a glob
  undeclared      each kept undeclared service gets one warning on stderr naming it and the project: it is not
                  declared in config.toml, so no target selects it and no gate covers it
  per service     one entry per container of it, every replica, in ps order; one absent entry when it has none
                  name     the service name
                  state, health  State, above
                  ports    published: the host ports docker reports bound, never a WSD_PORT_* value
                  handle   Name, else ID, else None
                  log_path None
                  since    started_at
                  absent: stopped, unknown, [], None, None, None
# registered deviation, decision:running-environments/provider-docker/service-declaration-support: the reference
# reported only the first container of each service (status.py:240-245) and no warning for an undeclared one
# (capability-limits.md, Declaration shapes). Replica entries share the service's name and differ in handle
```

### Logs

```text
# product:docker-health-and-logs, engineering:docker-observation-coverage; reference: logs.py:66-123,209-361
logs(call, patterns, options, sink)         # no scope environment
  load -> ConfigFault: configuration.md, Load failure
  prefix ""                                 -> Err exit 1; no call
  a pattern whose scope segment holds *, ?, or [   -> Err exit 1 naming each such pattern; no call
  targets := as lifecycle.md, Restart                (scope, svc) pairs, pattern then declaration order
  targets empty                             -> Err exit 1 naming the patterns; no call
  per target: compose_scope(scope): NoComposeFile | ComposeFileMissing -> code 1; else the containers call, whose
              failure is its code; no container -> one note on stderr naming the pair, and no reader
  any collected container Foreign (compose-calls.md, Ownership) -> Err exit 1 naming each foreign project; no reader
                                            starts and no record is written
  readers := one per container, targets in order, containers in number order
```

```text
reader      the logs call for one container: --tail N or --tail all from options.tail, --since and --until from
            options.since and options.until, --follow from options.follow; options.timestamps is the dispatch's
            to render and is not passed on
line        decoded as UTF-8, invalid bytes replaced
            matches ^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z)\s+(.*)$
                -> LogRecord { ts: Some(group 1, RFC 3339), env: scope, svc, msg: group 3 }
            any other line -> LogRecord { ts: None, env: scope, svc, msg: the line }, as the reference
                (logs.py:76-82,136); the dispatch keeps it and warns that time bounds were partly applied
            # env and svc come from the reader, never parsed from the line; a record never invents attribution
backlog     (no follow) the readers run one after another, on the calling thread, each to its end
follow      every reader runs at once, each on its own scoped thread (provider-contract.md, Threads), sending
            LogRecords into one bounded channel of 256 records; the calling thread, which alone holds the sink and
            call.diagnostics, writes them in arrival order, so a quiet container's lines wait behind at most the 256
            already queued, never behind another reader's end
stop        stream_until's stop answers true once call.interrupts.pending(), or once the sink answered Closed; every
            reader is then killed and reaped, and every thread joined, before logs returns; on stop the calling
            thread first drops the channel's receiver, so a reader blocked on a full channel gets a send error at
            once, polls its stop, and is killed and reaped like the rest
            (provider-contract.md, Logs, interrupt and stdout closed); no container is signalled
end         a reader that ends by itself, its container removed or its backlog done, ends only its own stream
exit        the largest code of the targets' failures and of readers that exited non-zero; a Stopped reader has no
            code; Ok when it is 0, else Err naming each failed <scope>/<svc> and its code
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (product:docker-health-and-logs): the reference follows one service at a time and never leaves the first while it runs
# (logs.py:303-339), and drops a wildcard-scope pattern silently beside a concrete one (logs.py:227-243) the containers
# call replaces `docker compose logs`, compose-calls.md, Calls: the reader set is fixed when the call begins, so a
# container recreated during --follow is not followed; its reader ends with the old container
```
