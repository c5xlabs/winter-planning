---
name: doctor-visible
external: github:paul-gross/winter#714
depends-on:
  - doctor-command
  - core-checks
  - port-and-band-checks
  - provision-check
  - skill-results
  - agent-results
---

# Show `winter doctor` in help, with its topic

Registers `doctor` visible and adds `crates/core/topics/doctor.md`, the topic of [doctor.md](../spec/doctor.md), System,
referenced from `root` as `context/architecture/changes.md`, A command, gives it. This is the closing step of
`doctor-command`'s hidden registration under
`decision:agent-ready-operation/workspace-diagnostics/hidden-until-complete`: every step of doctor.md, Run order, has
landed. Delivers the command row of the delivered
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md) and the whole run
order of `product:workspace-health-inventory` at the visible command.

## Change

- The `REGISTRATION` of `commands/doctor.rs` sets `hidden: false`.
- `crates/core/tests/root.rs` `REGISTERED` gains `doctor` in its sorted place, its length one more, as its comment asks
  of a newly visible command.
- `crates/core/topics/doctor.md` describes the command as doctor.md gives it: the sources in run order and what each
  checks, the three statuses, the human report and its footers, the `--json` events, the exit, and that no check repairs
  anything and a remediation is text only. `root.md` references it.

## Acceptance

- The exact-list test of `crates/core/tests/root.rs` (`workspace:component-test`) passes, so the root help lists
  `doctor`.
- A component test of `doctor --json` over a fixture workspace with a cloned project, an env with its worktree, a
  dormant env band, a standalone extension with one agent, an extension whose manifest holds `hooks = 1`, no provider
  configuration, and a valid `[provision]`: the `probe_result` sources come in the order `core`, `port`, `env-vars`, the
  failing extension's name, `services`, `provision`, `skills`, `agents`, each source's rows together.
- The topic coverage and command-span tests pass with `doctor` among the visible commands.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Recorded parity scenarios: `doctor-scenarios`.
