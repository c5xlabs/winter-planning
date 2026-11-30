---
name: doctor-checks
external: github:paul-gross/winter#486
depends-on:
  - supervisor-calls
---

# The doctor check and the version read

Adds the provider's `doctor` of [diagnostics.md](../spec/diagnostics.md), Checks and Version order, and wires it into
`ServiceProvider::doctor`. It builds on the presence check and the version call of [instances.md](../spec/instances.md),
Supervisor calls, with `CallEnvironment::Base`; the Version gate of
[lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md) reuses the read and the order. Delivers the prerequisite
bullet of `product:process-compose-instances` and the minimum-version bullet of
`product:process-compose-feature-limits`, under
`decision:running-environments/provider-process-compose/supervisor-compatibility`.

## Change

- `doctor::MIN_VERSION` is `(1, 122, 0)`. `read_version(stdout)` answers the version of the first line matching
  `^Version:\s*v?([0-9][0-9.]*)`, or none. `at_least_min(version)` follows Version order, the reference's `sort -V`: a
  version that stops short of 1.122.0's fields is lower.
- `doctor(call)` answers one `DoctorCheck` named `process-compose`: fail `process-compose is not on PATH` when the
  presence check fails; fail `could not read the process-compose version` without a version line; pass
  `process-compose <version>` at or above 1.122.0; fail `process-compose <version> is older than 1.122.0` below it.
  Every fail carries the remediation naming 1.122.0 and the installation URL.
- The version call is the one process it starts; it inspects no instance and writes no file.
- `ServiceProvider::doctor` of `ProcessCompose` calls it.

## Acceptance

- Unit tests of `read_version`: `Version: v1.122.0`, `Version: 1.122`, and a version on the second line are read;
  `version 1.122.0` is not.
- Unit tests of the order: 1.122.0, 1.122.0.1, 1.123, 2, and `1.122.0.` pass; 1.121.9, 1.99.0, 1, and 1.122 fail.
- Unit tests through `ServiceProvider` with a recording program port: each outcome's status, message, and remediation;
  the only call is `version` with the `Base` environment.
- `cargo dev gate slice` exits 0.
