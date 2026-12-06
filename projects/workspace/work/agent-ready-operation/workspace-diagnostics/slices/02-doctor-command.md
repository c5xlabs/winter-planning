---
name: doctor-command
external: github:paul-gross/winter#708
depends-on:
  - doctor-run
  - epic:parallel-workspaces/component-runtime
---

# `winter doctor` writes its results as events or a grouped report, hidden until every check lands

Adds `crates/core/src/commands/doctor.rs`, and `text` and `report_failed` in `doctor.rs`. Builds
[doctor.md](../spec/doctor.md), Flows for the command file, and Interfaces: Human report, Streams, JSON events, and
Counts and exit. The command row, `--json`, shape C, its event names, and the exit codes are the delivered
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md),
[output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), and
[results and exit codes](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
Delivers `product:actionable-health-outcomes`, `product:diagnostic-startup-failure`'s first bullet, and the no-mutation
bullet of `product:diagnostic-repair-separation` at the command, under
`decision:agent-ready-operation/workspace-diagnostics/degraded-startup`,
`decision:parallel-workspaces/component-runtime/color-policy`, and `decision:functional-parity`. The command is
registered with `hidden: true`, so help leaves it out while steps 1 to 3 and 7 to 9 land; `doctor-visible` shows it,
under `decision:agent-ready-operation/workspace-diagnostics/hidden-until-complete`.

## Change

- `commands/doctor.rs` registers `doctor [--json]` as `Registration::Command` with `hidden: true` and makes one call to
  `doctor::run`, handing it `cx.host`, `cx.interrupts`, the process environment, and a `Diagnostics` built from `cx.err`
  and `cx.log`, as `context/architecture/changes.md`, A command, gives a domain entry that loads the workspace itself.
- Its sink writes `started` and each `probe_result` through `Results::event` under `--json`, each flushed as it arrives.
  In human mode it pushes a clone of each `ProbeResult` onto a `Vec` and writes nothing.
- `DoctorEnd::Config` ends as `Termination::Config`, exit 1, with stdout empty under both forms. `DoctorEnd::Ended` ends
  as the `Termination` it holds.
- On `Ok(summary)` under `--json`, the command writes the `finished` event with `total`, `fails`, and `warns`. In human
  mode it writes `doctor::text` over the `Vec` through `output::text`, styled by `cx.out_is_terminal`; when that write
  succeeds and `fails > 0`, it calls `doctor::report_failed` with `cx.err_is_terminal`.
- The run then ends as `Termination::Reported`, exit 1, when `fails > 0`, and as `Termination::Success` otherwise,
  warnings included. A failed stdout write ends as results-and-exit-codes.md, A stdout that cannot be written, gives.
- `doctor.rs` gains `text`, the groups, result lines, remediation lines, glyphs, and stdout footers of Human report, and
  `report_failed`, the stderr footer through `diagnostics::notice`. The row names and their text stay in `doctor.rs`, so
  the command file holds none of them.
- A hidden command needs no topic (changes.md, A command).
- With `run` called, `lib.rs` drops the `#[allow(dead_code)]` that `doctor-run` put on `mod doctor`, and
  `context/standards/rust.md`, Lint attributes, drops its record of that allowance, as that section asks once the seam
  has its caller.
- `context/standards/testing.md`, Tiers, which lists the component tests calling an entry a command does reach, adds
  `crates/core/tests/doctor_probes.rs`, now that the command reaches `run_workspace_probe` and `run_extension_probes`
  through `run`: that test calls them directly, to run real scripts under the bounded fixture the section grants them.
- `context/standards/testing.md`, Tiers, the first bullet no longer says the probe-runner test runs "without wiring a
  command to it": that remains true of the hook-dispatch test alone.
- `context/architecture/structure.md`, the paragraph on the doctor probe runners and the lint runners, ends "…by name,
  so component tests call them directly (testing.md, Tiers); `winter doctor` reaches the probe runners through
  `doctor::run`, and `winter lint` the lint runners once it lands." in place of "so component tests call them before
  `winter doctor` and `winter lint` reach them." Its `checks.rs`, `checks/` row ends "No command file names them;
  `doctor` calls the probe runners." in place of "No command file names them yet."

## Acceptance

- Unit tests of `doctor::text` (`workspace:unit-test`): sources are grouped in first-seen order, each opened by an empty
  line and `[<source>]`; a result reads `<glyph> <name> — <message>`, without the `— <message>` part when the message is
  empty; `→ <remediation>` follows a `fail` with a non-empty remediation and never a `pass` or `warn`; the glyph alone
  carries SGR 32, 33, or 31 when the stream is a terminal, and no SGR otherwise; a run with warnings and no failure ends
  with an empty line and `! <warns> warn / <total> total`, an all-pass run with `✓ <total> pass`, and a run with a
  failure has no stdout footer.
- A unit test of `report_failed`: it writes an empty line, then `✗ <fails> fail / <warns> warn / <total> total`, red
  only when stderr is a terminal.
- A component test (`workspace:component-test`) of `doctor --json` over a fixture workspace with a standalone extension,
  a git checkout so the `standalone repo` row `core-checks` adds passes, whose manifest holds `hooks = 1` and no
  provider configuration: stdout is `started` first and `finished` last; the `probe_result`s under the extension and
  under `services` are, in order, the extension's `manifest` `fail` and the `services` `providers` `warn`; `finished`
  holds the `total`, `fails`, and `warns` of the `probe_result`s before it; each `probe_result` holds `source`, `name`,
  `status`, `message`, and `remediation`, `remediation` `null` where there is none; stderr is empty; the run ends
  `Termination::Reported`.
- A component test of human `doctor` over the same fixture: stdout holds the `[<extension>]` and `[services]` groups and
  no footer, and not the `providers` warning's remediation, which the `--json` run carries; stderr ends with
  `✗ <fails> fail / <warns> warn / <total> total`, counting the results stdout shows.
- A component test: with that manifest valid and no result failing, human stdout ends with
  `! <warns> warn / <total> total`, counting the results it shows, and both forms end `Termination::Success`.
- A component test with a stdout that fails on its first write: under `--json` the run ends with that write's ending,
  and stdout holds nothing more.
- Executable tests (`workspace:executable-test`): outside any workspace, and in a workspace whose configuration does not
  parse, `doctor` and `doctor --json` each exit 1 with stdout empty and stderr holding the configuration error, which
  names the file and the cause. The failing-manifest fixture exits 1 under both forms, with stderr empty under `--json`
  and holding the footer in human mode; the valid one, with no result failing, exits 0.
- A component test: no file of the fixture changes across the runs above, and no lock file appears.
- The exact-list test of `crates/core/tests/root.rs` passes with `REGISTERED` unchanged, so the root help does not list
  `doctor`; a component test: `doctor --help` succeeds.
- The topic coverage and command-span tests pass with `doctor` hidden.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The topic and the visible command: `doctor-visible`.
- The WARNING records of the agent walk on stderr: `agent-results`.
