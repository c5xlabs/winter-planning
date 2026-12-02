# Diagnostics

The process-compose provider's checks for `winter doctor`, which replace the reference's `workflow/doctor.sh`. `doctor`
is `ServiceProvider::doctor`, and the check record is `DoctorCheck` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain; how `winter doctor` collects the checks is that leaf's Doctor. Reference locations are `workflow/doctor.sh` of
the `winter-service-process-compose` repository at `7e80304`. Message wording is the binary's own
(`decision:functional-parity`).

## Domain

```rust
// crates/core/src/services/process_compose/doctor.rs — product:process-compose-instances,
// product:process-compose-feature-limits
// ServiceProvider::doctor. Reads only: the version call is the one process started; no instance is inspected and no
// file is written.
fn doctor(&self, call: &mut Invocation<'_, '_>) -> Vec<DoctorCheck>;
pub(crate) const MIN_VERSION: (u32, u32, u32) = (1, 122, 0);
```

## Interfaces

### Checks

```text
# decision:running-environments/provider-process-compose/supervisor-compatibility: the version is the baseline up also
# enforces (lifecycle-and-recovery.md, Version gate); reference: workflow/doctor.sh:1-46
1  "process-compose"
     find_program fails                       -> fail "process-compose is not on PATH"
     `process-compose version` (instances.md, Supervisor calls, CallEnvironment::Base); the first stdout line
     matching ^Version:\s*v?([0-9][0-9.]*) gives the version
       no such line                           -> fail "could not read the process-compose version"
       the version, compared with 1.122.0 as Version order gives, at or above it
                                              -> pass "process-compose <version>"
       otherwise                              -> fail "process-compose <version> is older than 1.122.0"
     every fail carries the remediation: install process-compose 1.122.0 or newer from
     https://f1bonacc1.github.io/process-compose/installation/ and put it on PATH
```

### Version order

```text
# reference: workflow/doctor.sh:29-32, version_at_least, which passes when `sort -V` puts 1.122.0 first
fields      the version split at ".", each field a decimal number; an empty field, from a trailing or doubled ".",
            is dropped
order       field by field from the left, as numbers; when every field of the shorter equals the longer's, the shorter
            is lower, as `sort -V` orders a version before one that extends it
so          1.122.0, 1.122.0.1, 1.123, and 2 pass; 1.121.9, 1.99.0, 1, and 1.122 fail: `1.122` is older than 1.122.0
used by     this check and the Version gate of lifecycle-and-recovery.md, which reads the version as this check does
```

Doctor checks the version only; the socket length limit and the Linux-only recovery are stated by the decisions, not
checked here.
