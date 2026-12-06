# Doctor

`winter doctor [--json]`: the run order, the record each check yields, the human report, the JSON events, the counts,
and the exit. The core, port, env-vars, and provision checks are [core-checks.md](./core-checks.md); the results taken
from other epics' functions are [borrowed-results.md](./borrowed-results.md). The command's row and shape are
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md) and
[output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), Shape per
command. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## System

```text
crates/core/src/commands/doctor.rs     the node and --json; the sink; the finished event; the ending
crates/core/src/doctor.rs              the domain entry `run`: load, resolve, then each step below in order; the human
                                       text of Human report, so no row name such as `registry drift` sits in the
                                       command file, whose text crates/dev/src/architecture.rs scans
crates/core/src/doctor/workspace.rs    core-checks.md, Core
crates/core/src/doctor/envs.rs         core-checks.md, Registry and env discovery, Port, Env bands
crates/core/src/doctor/provision.rs    core-checks.md, Provision
crates/core/src/doctor/borrowed.rs     borrowed-results.md
crates/core/topics/doctor.md           the command's topic, referenced from root (context/architecture/changes.md):
                                       the sources in run order and what each checks, the three statuses and that
                                       only a fail exits 1, the --json events, and that doctor repairs nothing and
                                       names the command that does
```

### Run order

`product:workspace-health-inventory`; reference `modules/doctor/doctor_service.py:62-112`.

| # | Source                          | Results                                                                                                                                           | Built by                                                                                                                                                                    | Ports                               |
| - | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| 1 | `core`                          | `git binary`, `.winter/config.toml`, `project repo: <n>`…, `standalone repo: <n>`…, `env: <e>`… or `envs`, `extension symlinks`, `AGENTS.md shim` | core-checks.md, Core                                                                                                                                                        | files; programs (git); the registry |
| 2 | `port`                          | `port config invariant`, then `registry: <e>`… or `registry drift`                                                                                | core-checks.md, Port                                                                                                                                                        | files; the registry                 |
| 3 | `env-vars`                      | `env band: <e>`… or `env bands`                                                                                                                   | core-checks.md, Env bands                                                                                                                                                   | files; the registry                 |
| 4 | `project`                       | the workspace's `doctor` probe                                                                                                                    | `checks::run_workspace_probe` ([invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md), Check results)      | files; programs (the probe)         |
| 5 | prefix, or name                 | each adopted extension's `doctor` probe; `manifest` (`product:contributed-health-observations`)                                                   | `checks::run_extension_probes` (same)                                                                                                                                       | files; programs (the probes)        |
| 6 | `service-<backend>`, `services` | each provider's checks                                                                                                                            | `services::doctor_checks` ([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md), Doctor); borrowed-results.md | `DispatchPorts`                     |
| 7 | `provision`                     | `provision manifest: project`…                                                                                                                    | core-checks.md, Provision                                                                                                                                                   | none: the loaded configuration      |
| 8 | `skills`                        | skill rows                                                                                                                                        | `harness::drift::skill_drift`; borrowed-results.md                                                                                                                          | files                               |
| 9 | `agents`                        | agent rows, `agent names: uniqueness`, `agent model overrides: targets`                                                                           | `known_agents`, `agent_drift`; borrowed-results.md                                                                                                                          | files                               |

Under `adopt_extensions = "none"`: step 5 yields nothing (`adopts`, Doctor), step 8 only its workspace rows, step 9
nothing; steps 1–4, 6, and 7 run as under every mode.

Registered deviations of the order:

- `decision:agent-ready-operation/workspace-diagnostics/python-probe`: no `python version` result between `git binary`
  and `.winter/config.toml` (`modules/doctor/core_probe_service.py:54,122-139`).
- `decision:running-environments/service-orchestration/doctor-provider-sources`: step 6 replaces the reference's last
  step, the `capabilities` probe (`modules/doctor/doctor_service.py:104-106`,
  `modules/doctor/capability_probe_service.py`); its position is provider-contract.md's.
- `decision:workspace-provision-handlers`: step 7 checks no extension manifest
  (`modules/provision/manifest_probe_service.py:368,380-426`).

## Domain

```rust
// crates/core/src/doctor.rs — product:actionable-health-outcomes, engineering:health-result-isolation
pub(crate) struct Summary { pub total: usize, pub fails: usize, pub warns: usize }

pub(crate) enum DoctorEvent<'r> { Started, Result(&'r ProbeResult) }   // checks::ProbeResult, invocation-contract.md
// Called once with Started, then once per result in run order. An Err stops the run: no later step starts, and
// run answers DoctorEnd::Ended with it.
pub(crate) type DoctorSink<'s> = dyn FnMut(DoctorEvent<'_>) -> Result<(), Termination> + 's;

pub(crate) enum DoctorEnd { Config(Box<ConfigError>), Ended(Termination) }

// The domain entry; loads the workspace itself, as provision::run does, and builds DispatchPorts from host,
// interrupts, env, and services::builtin(). Every step returns Vec<ProbeResult> and none returns Err.
pub(crate) fn run(ports: &Ports<'_>, host: &dyn ProviderHost, interrupts: &Interrupts, env: &ProcessEnv,
    diagnostics: &mut Diagnostics<'_>, start: &Path, sink: &mut DoctorSink<'_>) -> Result<Summary, DoctorEnd>;

// The failing footer, on stderr through diagnostics::notice; the command file calls it after a successful human
// stdout write, as `agents` calls matrix::report_unmatched (context/architecture/changes.md).
pub(crate) fn report_failed(summary: &Summary, terminal: bool, diagnostics: &mut Diagnostics<'_>);
```

## Flows

```text
# decision:agent-ready-operation/workspace-diagnostics/degraded-startup; product:diagnostic-startup-failure
# reference: modules/doctor/handler.py:28-32, doctor_service.py:62-63
run
  workspace := config_load::load(ports.files, start)
      Err -> DoctorEnd::Config, sink never called              # outside a workspace: RootNotFound
  sink(Started)
  set       := extensions::resolve(ports.files, &workspace)    # once; steps 5, 8, 9 read set.extensions
  registry  := core-checks.md, Registry and env discovery      # once; steps 1, 2, 3 read it
  dirs      := env_dirs(ports.files, &workspace.root)          # once; steps 2, 3 read it
  steps 1–9 in order; each result -> sink(Result), counted by status
  Ok(Summary)

commands/doctor.rs
  sink, human           -> pushes a clone of each Result's ProbeResult onto a Vec; Ok
  load Err(Config(e))   -> Termination::Config(e): its diagnostic names the file and cause; stdout empty, --json too
  Err(Ended(t))         -> t
  Ok(s), --json         -> Results::event(finished); an Err -> that ending
  Ok(s), human          -> output::text(doctor::text over the sink's Vec); not Success -> that
                           ending; else s.fails > 0 -> report_failed
  then                  -> s.fails > 0: Termination::Reported; else Termination::Success
```

No interrupt is deferred.

## Interfaces

### Human report

The command file passes the sink's Vec of `ProbeResult` clones to `doctor::text` after `run` returns
(`modules/doctor/doctor_reporter.py:54-97`).

```text
# product:actionable-health-outcomes; reference: modules/doctor/doctor_reporter.py:9-19,54-97
groups       each source in first-seen order: an empty line, "[<source>]", then that source's results in run order
result       "  <glyph> <name>", then " — <message>" when message is not empty
remediation  "      → <remediation>" on the next line, only for status fail with remediation Some and not empty
             # a pass's or warn's remediation reaches --json alone
glyph        pass "✓" green (SGR 32), warn "!" yellow (33), fail "✗" red (31); the glyph alone is styled
footer       fails > 0   stderr, report_failed: an empty line, then "✗ <fails> fail / <warns> warn / <total> total", red
             warns > 0   stdout, after the groups: an empty line, then "! <warns> warn / <total> total", yellow
             otherwise   stdout, after the groups: an empty line, then "✓ <total> pass", green
colour       stdout styles by cx.out_is_terminal, the stderr footer by cx.err_is_terminal
             (decision:parallel-workspaces/component-runtime/color-policy); the footer is a row of the result, not
             a diagnostic
```

```text
# an excerpt: "…" marks elided rows and groups, every one of them a pass; the footer's counts include them and
# illustrate the form "✗ <fails> fail / <warns> warn / <total> total"
                                                    # stdout
[core]
  ✓ git binary — git 2.47
  ✓ .winter/config.toml — parses
  …
  ✗ env: alpha — api on `main` (expected `alpha`)
      → Run `winter ws init alpha` to reconcile worktrees.
  …

[port]
  ✓ port config invariant — envs_per_workspace=48 >= len(env_aliases)+2=26
  ! registry: scratch — env directory exists but has no registry entry — created before the registry or manually
…
                                                    # stderr

✗ 1 fail / 1 warn / 14 total
```

### Streams

| Content                                                                               | Stream                                                               |
| ------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Groups, results, the pass and warn footers; every `--json` event                      | stdout, through `output`                                             |
| The fail footer (human only)                                                          | stderr, `report_failed`                                              |
| The configuration error of a load that fails                                          | stderr, the process boundary                                         |
| WARNING records of the agent walk; a provider's own diagnostics (borrowed-results.md) | stderr, `diagnostics`                                                |
| A probe's stderr                                                                      | captured; read only as invocation-contract.md, Probe protocol, gives |

### JSON events

Shape C; event names `started`, `probe_result`, `finished` (output-formats.md, Shape per command). Each event is one
`Results::event` call, written and flushed as its result arrives.

```json
{"type": "started"}
{"type": "probe_result", "source": "core", "name": "git binary", "status": "pass", "message": "git 2.47", "remediation": null}
{"type": "finished", "total": 14, "fails": 1, "warns": 2}
```

| Event          | Field         | Value                                                   |
| -------------- | ------------- | ------------------------------------------------------- |
| `started`      | —             | written after the load succeeds, before the first check |
| `probe_result` | `source`      | `ProbeResult.source`                                    |
|                | `name`        | `ProbeResult.name`                                      |
|                | `status`      | `"pass"`, `"warn"`, or `"fail"`                         |
|                | `message`     | string, `""` when none; message text, its wording free  |
|                | `remediation` | string, or `null` when None; always present             |
| `finished`     | `total`       | integer: every `probe_result` written                   |
|                | `fails`       | integer: those with status `fail`                       |
|                | `warns`       | integer: those with status `warn`                       |

Reference: `modules/doctor/doctor_reporter.py:100-138`, `modules/doctor/models.py:7-28`. No footer, no stderr line,
under `--json`.

### Counts and exit

```text
# product:actionable-health-outcomes; reference: modules/doctor/doctor_service.py:19-27,108-111; handler.py:28-32
total   every result passed to the sink; passes are total - fails - warns
exit    fails > 0 -> 1, Termination::Reported; otherwise 0, warnings alone included
        (results-and-exit-codes.md, Exit codes: any failed doctor probe)
        a failed stdout write ends as results-and-exit-codes.md, A stdout that cannot be written, gives
        a configuration that cannot be loaded -> Termination::Config, exit 1
```

[results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md)

### Read-only

```text
# engineering:builtin-diagnostic-authority; product:diagnostic-repair-separation
files       ReadFiles alone: is_file, is_dir, exists, entries, read_link, read
programs    `git --version`; `git rev-parse --abbrev-ref HEAD` per worktree (core-checks.md); the probes
            (invocation-contract.md); each provider's `declared` and `doctor`, which read only (provider-contract.md)
registry    state_registry::read_in_order alone
remediation text only; nothing runs it
```
