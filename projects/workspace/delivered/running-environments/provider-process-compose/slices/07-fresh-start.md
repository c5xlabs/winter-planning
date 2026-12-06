---
name: fresh-start
external: github:paul-gross/winter#487
depends-on:
  - declaration-loader
  - socket-and-lock
  - supervisor-calls
  - stale-recovery
  - doctor-checks
---

# `up` of an absent instance, and the rendered project file

Adds `render` of [supervisor-config.md](../spec/supervisor-config.md) and the provider's `up` of
[lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md) for an instance that is absent or stale: Selection for
`up`, the Version gate, steps 1 to 10 with Fresh start, and Waves. `ServiceProvider::up` calls it. `render` lands with
`up`, its one caller, because its input holds the `pub(crate)` `PcService` (declarations.md, Domain). Delivers
`engineering:process-compose-rendered-values`, the missing-root and conflicting-mutation bullets of
`product:process-compose-instances`, and the partial-up, fresh-values, probe, retry, and restart-policy bullets of
`product:process-compose-launch`, with the precedence bullet of `product:process-compose-feature-limits`, under
`decision:running-environments/scope-environment/lookup-execution-policy`,
`decision:running-environments/provider-process-compose/portable-declarations`, and
`decision:running-environments/provider-process-compose/supervisor-compatibility`, whose version refusal in `up` and
budget-derived failure threshold are registered deviations.

## Change

- `config::render(input)` answers the project file of supervisor-config.md, Project file and Process: one process per
  service of the scope, enabled or not, with `command`, `working_dir`, `log_location`, `log_configuration`, `disabled`,
  `availability`, `readiness_probe`, and `depends_on`, and no `environment`, `shell`, `namespace`, `replicas`, or
  `ports` field. `PcService` gains `cmd`, and `Restart` gains `policy` with `RestartPolicy`, stored by `load` from here,
  their first reader (`declaration-loader` checks them and drops them).
- `command` is the Launch line: `winter env <scope> --resolve` evaluated, one `export` per `[service.env]` entry with
  the value escaped and `$` left live, then `cmd`; it holds no resolved value. `availability` follows Restart
  precedence. `readiness_probe` has period 1, failure threshold `max(1, ceil(budget))`, `timeout_seconds` only when
  declared, and an `http_get` check split as `urlsplit` splits the target, or an `exec` check. Probe targets substitute
  `${NAME}` from `RenderInput.environment`, never `[service.env]`; an unset name is `UnsetProbeVariable` and a URL port
  outside 0..=65535 `ProbeUrl`.
- `lifecycle::up(call, target, env, budget)`: a scope root that is not a directory is `MissingRoot` with nothing
  created; a failed load is `PcFailure::Declarations`; a scope with no declared service writes one warning and makes no
  call. Then the presence check and the Version gate: `process-compose version` with `CallEnvironment::Base`, read by
  `read_version` and ordered by Version order; no version line is `VersionUnreadable`, below 1.122.0 is `VersionTooOld`,
  and no other call is made.
- Selection: the declared services the target's glob matches, case-sensitive, then their transitive `depends_on`
  closure; no match is `NoMatch`.
- `take_lock`, then `inspect`: `Stale` recovers and continues as `Absent`; `Malformed` is `PcFailure::Malformed`.
  `<state>/logs` is created one level. Fresh start renders with nothing enabled, replaces `config.json`, removes
  `state.json`, launches, records the daemon identity, and runs Waves over the selection: each wave of the dependency
  depth renders, replaces `config.json`, and runs `project update`.
- Until `live-update` lands, a `Live` instance answers `ProviderFailure { exit: 1 }` naming the action, with no call
  made after `inspect`.
- Every supervisor call of `up` but the version call carries `CallEnvironment::Launch(env)`. Any failure ends the
  action, and nothing done before it is undone.
- `PcFailure` gains `Declarations`, `Render`, `VersionTooOld`, `VersionUnreadable`, `NoMatch`, and `Malformed` where it
  lacks them; the payloads `PcDeclarationError`, `PcFault`, `PcViolation`, `PcField`, and `RenderError` become `pub` and
  are re-exported with the variant that holds them (instances.md, System, Visibility). `RenderInput` and `RenderError`
  are added in `config.rs`. `context/architecture/structure.md` gains the project file among the uses of `serde_json`.

## Acceptance

- Unit tests of `render`, one comparing the whole process object of a probed `db` and of an unprobed `api` that depends
  on it and on `db`: `api`'s `depends_on` gives `db` `process_healthy`, and a dependency without a probe
  `process_started`; `working_dir` is the lexical normal form of `./sub/../app` under the scope root; `log_location` is
  `<state>/logs/<name>.log` and `log_configuration` is `{"flush_each_line": true, "add_timestamp": true}`; neither
  object has `environment`, `shell`, or `ports`.
- Unit tests of the Launch line: the scope name and an env key are quoted as `shlex.quote` quotes; a value holding `\`,
  `"`, `` ` ``, and `$X` renders `\\`, `\"`, `` \` ``, and `$X`.
- Unit tests of Restart precedence: restart alone; restart with startup, startup ignored; startup with `retries = 3` and
  no `retry_delay`, giving `backoff_seconds` 2.0 and `max_restarts` 3; startup with `retries = 0`, giving no field.
- Unit tests of the probe and Probe values: budget 120 s gives threshold 120 and 0.4 s gives 1; `https://h/p?q=1` gives
  port 443 and path `/p?q=1`; `http://h:0` gives port 80; `http://h:99999` is `ProbeUrl`; `${PORT}` comes from the
  environment and not from `[service.env]`.
- A unit test of Definition identity: two renders whose environments differ only in a value no probe target references
  give equal objects; changing a referenced value changes only that process's probe; changing the budget changes every
  probed process's probe; `enabled` changes only `disabled`.
- Unit tests through `ServiceProvider` with a recording program port and the in-memory host of
  `epic:running-environments/service-orchestration`: `up alpha/api`, where `api` depends on `db`, on an absent instance
  makes the calls version, launch, list, update with `{db}` enabled, and update with `{db, api}` enabled, in order, and
  records `state.json`; declaration order `api, db` and `db, api` give the same waves.
- Unit tests: a missing root creates nothing and makes no call; version 1.121.0 and version `1.122` are `VersionTooOld`
  with only the version call made; a `Malformed` list is `PcFailure::Malformed` with no file replaced; a `Stale`
  instance with a dead recorded session is reaped before the launch; an unset `${PORT}` in an unselected service's probe
  fails before `config.json` is replaced and before the launch.
- `cargo dev gate slice` exits 0.
