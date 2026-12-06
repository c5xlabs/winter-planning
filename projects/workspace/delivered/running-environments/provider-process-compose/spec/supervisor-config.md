# Supervisor configuration

The translation of one scope's declarations ([declarations.md](./declarations.md)) into the process-compose project file
the supervisor loads, `<state>/config.json`. Where the file lives and when it is written is
[instances.md](./instances.md) and [lifecycle-and-recovery.md](./lifecycle-and-recovery.md). Reference locations are
paths under `src/process_compose_orchestrator/` of the `winter-service-process-compose` repository at `7e80304`; the
supervisor behaviour cited is process-compose 1.122.0 as observed. JSON whitespace and number spelling are free under
`decision:functional-parity`.

## Domain

```rust
// crates/core/src/services/process_compose/config.rs — engineering:process-compose-rendered-values
// Pure: reads no file, starts no process, runs no lookup.
pub(crate) struct RenderInput<'a> {
    pub scope: &'a PcScope,                    // instances.md
    pub services: &'a [PcService],             // the scope's list, declaration order
    pub enabled: &'a BTreeSet<String>,         // names rendered without `disabled`
    pub environment: &'a [(OsString, OsString)], // the up call's launch environment, applied (Probe values)
    pub budget: Duration,                      // the up call's budget (Readiness probe)
}
pub(crate) fn render(input: &RenderInput<'_>) -> Result<serde_json::Value, RenderError>;

#[derive(Debug, thiserror::Error)]
pub(crate) enum RenderError {
    UnsetProbeVariable { service: String, variable: String },  // a ${NAME} the environment lacks
    ProbeUrl { service: String, target: String },             // a URL whose port is not a number in 0..=65535
}
```

## Data

### Project file

```text
# reference: modules/instance/config_renderer.py:38-48
{
  "version": "0.5",
  "disable_env_expansion": true,          # the supervisor expands no $NAME in any field
  "processes": { <name>: <process>, ... } # every service of the scope, enabled or not; key order is not functional
}
```

### Process

| Field               | Value                                                                                         | Reference               |
| ------------------- | --------------------------------------------------------------------------------------------- | ----------------------- |
| `command`           | the launch line (Launch line)                                                                 | `config_renderer.py:59` |
| `working_dir`       | `<scope root>/<lexical normal form of cwd>` when `cwd` is present and not `""`, else the root | `config_renderer.py:60` |
| `log_location`      | `<state>/logs/<name>.log` (instances.md, State layout)                                        | `config_renderer.py:61` |
| `log_configuration` | `{"flush_each_line": true, "add_timestamp": true}`; no rotation key                           | `config_renderer.py:62` |
| `disabled`          | `true` when the name is not in `enabled`; absent otherwise                                    | `config_renderer.py:64` |
| `availability`      | Restart precedence; absent when it gives none                                                 | `config_renderer.py:66` |
| `readiness_probe`   | Readiness probe; absent without `[service.health]`                                            | `config_renderer.py:69` |
| `depends_on`        | `{<dep>: {"condition": <c>}}` per item, in declared order                                     | `config_renderer.py:71` |
|                     | `<c>` = `"process_healthy"` when the dependency declares health, else `"process_started"`     |                         |

No `environment`, `shell`, `namespace`, `replicas`, or `ports` field is written. The supervisor runs `command` with its
default shell, `bash -c` on Linux in 1.122.0.

### Launch line

```text
# product:process-compose-launch, decision:running-environments/scope-environment/lookup-execution-policy
# reference: config_renderer.py:79-84
parts, joined by "; ":
  __winter_env="$(winter env <quote(scope name)> --resolve)" || exit 1
  eval "$__winter_env"
  export <quote(KEY)>="<escape(VALUE)>"         one per [service.env] entry, in table order
  <cmd>                                          as declared
quote       shlex.quote, as env-command.md, Lines, defines it
escape      \ -> \\, " -> \", ` -> \`; `$` is left live, so a value may reference a scope variable or an earlier key
winter      looked up on the supervisor's PATH when the process starts; the binary does not substitute its own path
```

So every start of the process, a supervisor restart included, runs `winter env <scope> --resolve` in the process's own
shell and gets fresh scope values (env-command.md); a failing lookup ends the process with exit 1 before `<cmd>` runs.
The command text holds no resolved value, so a refreshed lookup changes no definition.
[env-command.md](../../../../delivered/running-environments/scope-environment/spec/env-command.md) owns the output the
line evaluates.

### Restart precedence

```text
# product:process-compose-feature-limits,
# decision:running-environments/provider-process-compose/supervisor-compatibility
# reference: config_renderer.py:87-102
[service.restart] present
    -> {"restart": <policy>, "backoff_seconds"?: <backoff_seconds>, "max_restarts"?: <max_restarts>}
       each optional key only when declared; [service.startup] is ignored entirely
[service.restart] absent, [service.startup] present with retries > 0
    -> {"restart": "on_failure", "backoff_seconds": <retry_delay>, "max_restarts": <retries>}
       retry_delay defaults to 2.0; the policy holds for the process's lifetime, not only its first start
otherwise
    -> no availability field: the supervisor's default, no restart
<policy>    "no", "on_failure", "always", as declared
values      passed as declared; what max_restarts 0 means is the supervisor's
```

### Readiness probe

```text
# product:process-compose-launch, engineering:process-compose-rendered-values; reference: config_renderer.py:104-121
{"period_seconds": 1, "failure_threshold": <n>, "timeout_seconds"?: <timeout>, <check>}
<n>                     max(1, ceil(budget in seconds)): one probe a second for as long as the up waits, so the
                        supervisor does not fail a slow starter before the caller's budget ends
                        registered deviation, decision:running-environments/provider-process-compose/
                        supervisor-compatibility: the reference fixes 120 whatever the budget
                        (config_renderer.py:32); a changed --timeout changes the definition of every probed
                        process, so the next update restarts a running one (Definition identity)
timeout_seconds         only when health.timeout is declared; otherwise the supervisor's default applies
<check> url             target after Probe values, split as Python's urllib.parse.urlsplit splits it:
                          {"http_get": {"scheme": scheme or "http", "host": hostname or "localhost",
                                        "port": port when present and not 0, else 443 for https, else 80,
                                                (an explicit :0 becomes the default, as `parts.port or …` does),
                                        "path": (path or "/") + ("?" + query when a query is present)}}
                          a port that is not a number in 0..=65535 -> RenderError::ProbeUrl
<check> cmd             {"exec": {"command": target after Probe values}}; the supervisor runs it with its own
                        environment, not the process's: [service.env] and the evaluated scope values do not reach it
```

### Probe values

```text
# engineering:process-compose-rendered-values,
# decision:running-environments/provider-process-compose/portable-declarations
# reference: config_renderer.py:124-131
reference     ${NAME}, NAME = [A-Za-z_][A-Za-z0-9_]* (service-declarations.md, Derived values); a bare $NAME is
              left as written
value         NAME's value in RenderInput.environment: the binary's environment snapshot with the up call's
              LaunchEnvironment applied (remove, then env), as the supervisor daemon receives it
              (instances.md, Supervisor calls); [service.env] is not consulted
unset         RenderError::UnsetProbeVariable naming the service and NAME; rendering covers every service of the
              scope, selected or not, so the up fails before config.json is replaced or any launch or update call
              is made
persistence   the substituted target is written into config.json: a probe target is the one resolved value the
              project file holds. config.json is created with the process umask, beside the logs
              the daemon also holds the scope values of the up that launched it in its own environment
```

### Definition identity

```text
# engineering:process-compose-rendered-values
a process's definition is its rendered object above; `project update` restarts a process whose object changed
and keeps the identity of one whose object did not (lifecycle-and-recovery.md, Update effects)
unchanged by a lookup refresh   command, working_dir, log fields, availability, depends_on
changed by a lookup refresh     readiness_probe, when its target references a value that changed: the next up
                                restarts that process (decision:running-environments/provider-process-compose/
                                portable-declarations)
changed by the up budget        readiness_probe.failure_threshold (Readiness probe)
changed by selection            disabled, which only ever moves a non-running process (lifecycle-and-recovery.md, Up)
```
