---
name: doctor-run
external: github:paul-gross/winter#707
depends-on:
  - epic:parallel-workspaces/workspace-configuration
  - epic:agent-ready-operation/extension-declarations
  - epic:agent-ready-operation/executable-extensions
  - epic:running-environments/service-orchestration
---

# The doctor run: load, the run order, the counts, and the probe and provider steps

Adds `crates/core/src/doctor.rs` and its child modules: `Summary`, `DoctorEvent`, `DoctorSink`, `DoctorEnd`, and `run`
of [doctor.md](../spec/doctor.md), Domain and Flows; `Registry` and `env_dirs` of
[core-checks.md](../spec/core-checks.md), Registry and env discovery; and `providers` of
[borrowed-results.md](../spec/borrowed-results.md), Providers. `run` holds the order of doctor.md, Run order, and calls
the three steps whose results come whole from their owners' functions: steps 4 and 5, `checks::run_workspace_probe` and
`checks::run_extension_probes` of the executable-extensions
[invocation contract](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md),
Check results, and step 6, `services::doctor_checks` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Doctor. Each other step lands at its position in its own slice. Delivers the probe, provider, and adoption bullets of
`product:workspace-health-inventory` for steps 4 to 6, `product:contributed-health-observations`, the counts of
`product:actionable-health-outcomes`, and the step contract of `engineering:health-result-isolation`: every step answers
`Vec<ProbeResult>` and none answers `Err`. Under
`decision:agent-ready-operation/workspace-diagnostics/degraded-startup`,
`decision:running-environments/service-orchestration/doctor-provider-sources`, and
`decision:agent-ready-operation/execution-policy`. Nothing calls `run` until `doctor-command`.

## Change

- `lib.rs` gains `mod doctor`, carrying `#[allow(dead_code, reason = "the doctor command calls run")]`: nothing calls
  `run` yet and the gate's `clippy` step denies warnings, so `context/standards/rust.md`, Lint attributes, records the
  allowance as a shared seam landing before the change that uses it, under the sentence that permits one, to be removed
  when the command calls `run`; no other module carries such an allowance today. `doctor.rs` declares `workspace`,
  `envs`, `provision`, and `borrowed`; `doctor/workspace.rs` and `doctor/provision.rs` land present and empty, as
  `context/architecture/changes.md`, What stays a shared edit, has it for work built as parallel changes.
- `run` loads the workspace with `config_load::load(ports.files, start)`. A load error answers `DoctorEnd::Config`, and
  the sink is never called. Otherwise `run` calls the sink with `Started`, resolves the extension set once with
  `extensions::resolve`, reads the registry once into `Registry`, keeping an `Err` rather than reading it as empty, and
  lists `env_dirs` once, binding the two as `_registry` and `_dirs`, the shared seam `core-checks` and
  `port-and-band-checks` each read and rename, since the gate denies the unused-variable warning. It then runs steps 4,
  5, and 6 in order, hands each result to the sink, and counts it by status into `Summary`.
- An `Err` from the sink ends the run: `run` answers `DoctorEnd::Ended` with it, and no later step starts.
- `run` builds `DispatchPorts` from `host`, `interrupts`, `env`, and `services::builtin()`. It defers no interrupt.
- `envs.rs` holds `Registry`, the answer of `state_registry::read_in_order`, and `env_dirs`: each directory entry of
  `<root>` that holds a child directory with a `.git` file, sorted by name, its name shown lossily when not UTF-8. A
  child whose `.git` is a directory does not count, and an entry whose child listing fails is no env. A `<root>` that
  cannot be listed is `Err`, under `decision:reference-crashes`.
- `borrowed.rs` holds `providers`: one `ProbeResult` per `SourcedCheck`, in the order `doctor_checks` returns, with a
  `None` message read as `""` and the remediation as given.
- Under `adopt_extensions = "none"`, step 5 yields nothing through `extensions::adopts`; steps 4 and 6 run under every
  mode.
- `context/architecture/structure.md` gains the `doctor.rs`, `doctor/` row: the files of doctor.md, System, and the
  modules the Domain sections of the three spec files name.
- The run writes no file and takes no lock.

## Acceptance

- Unit tests of `run` (`workspace:unit-test`) over `MemoryFiles`, a fake program port, and `MemoryHost`: with no
  `.winter/config.toml` at or above `start`, and with one that does not parse, `run` answers `DoctorEnd::Config` and the
  sink is never called.
- A unit test: a workspace with no `doctor` probe, a standalone extension whose manifest holds `hooks = 1`, and no
  provider configuration gives the sink `Started` first; the results it then gets under the extension's name and under
  `services` are, in order, a `fail` named `manifest` and the `warn` named `providers` with message
  `no service provider is active`; and `Summary`'s total, fails, and warns count the results the sink got, by status.
- A unit test: a workspace whose `doctor` probe script is missing gives a `fail` under `project` before the extension's
  and the provider's results, which still follow.
- A unit test: a workspace probe that the fake port answers with a pass line and a warn line gives those two results
  under `project`, and the port saw the call with no timeout.
- A unit test: under `adopt_extensions = "none"`, no result carries the extension's name, and a declared workspace
  probe's results under `project` and the `services` result still come.
- A unit test: a sink that answers `Err` for the first result makes `run` answer `DoctorEnd::Ended` with that `Err`,
  after two sink calls.
- A unit test: a writer port that records every call records none across the runs above.
- Unit tests of `providers`: with no provider configuration it answers the one `services` row with the owner's
  remediation; a malformed `.winter/config/service-tmux/config.toml` gives a `fail` named `configuration` under
  `service-tmux` first, with a remediation naming that file; a check whose message is `None` has message `""`.
- Unit tests of `env_dirs` over `MemoryFiles`: `alpha/api/.git` as a file makes `alpha` an env; `projects/api/.git` as a
  directory does not make `projects` one; an entry whose child listing fails is left out; the names come sorted; a
  `<root>` whose listing fails answers `Err`.
- The architecture tests (`workspace:architecture`) pass with the `doctor` row.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The command, the human report, the `--json` events, and the exit: `doctor-command`.
- Steps 1, 2, 3, 7, 8, and 9: `core-checks`, `port-and-band-checks`, `provision-check`, `skill-results`, and
  `agent-results`.
