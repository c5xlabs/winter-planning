---
name: provider-doctor-checks
external: github:paul-gross/winter#429
depends-on:
  - activation
---

# The providers' checks for `winter doctor`

Adds `SourcedCheck` and `doctor_checks` of [provider-contract.md](../spec/provider-contract.md), Doctor: for each
backend in provider order, the old layout as one failing `configuration layout` check, an active provider's failing
`declared` as one failing `configuration` check, then the provider's own `doctor` checks, and one warning `providers`
check of source `services` when no backend is active. Reads only. Delivers the doctor half of
`product:provider-binding`, keeping an absent provider distinguishable from a healthy one, under
`decision:running-environments/service-orchestration/doctor-provider-sources`, a registered deviation for each of its
three rows. Nothing in this epic calls it: `epic:agent-ready-operation/workspace-diagnostics` does.

## Change

- `services.rs` gains both items; `lib.rs`'s `services` line gains `SourcedCheck` and `doctor_checks`, permanent, their
  first non-test reader being `epic:agent-ready-operation/workspace-diagnostics`. Each check's source is
  `service-<backend>`, the configuration directory a person edits.
- Removed layout of a backend: one `Fail` check naming both paths, remediation to move the directory, and no other check
  for that backend.
- An active backend: its `declared` first, called directly and not through `declared_index`, so nothing is written on
  stderr; a name two providers declare is not a doctor check; `Err` is one `Fail` `configuration` check with the
  failure's message and a remediation naming `<root>/.winter/config/service-<backend>/config.toml`; then every
  `DoctorCheck` of its `doctor`, in the order returned. An inactive backend gives nothing.
- No active backend: one `Warn` check, name `providers`, message `no service provider is active`, remediation naming
  each backend's configuration path.

## Acceptance

- Unit tests over test implementations: no configuration answers the one `services` warning; tmux active with two checks
  answers those two with source `service-tmux`; tmux's `declared` failing answers its `configuration` failure before its
  own checks.
- A unit test: the old docker layout with tmux active answers docker's `configuration layout` failure, then tmux's
  checks, and calls no docker method.
- A unit test: a failing `declared` writes nothing to the `Diagnostics`.
- A unit test: no `up`, `down`, `status`, `restart`, or `logs` is recorded.
- `cargo dev gate slice` exits 0.

## Out of scope

- Where the checks sit among the doctor's probes, their rendering as probe results, and the exit of a failed one:
  `epic:agent-ready-operation/workspace-diagnostics`.
