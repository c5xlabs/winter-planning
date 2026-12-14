# Rebrand Blizzard as Winter Fleet: sequence

A queued assignment can outlive the command it tells a worker to run. Switch callers while the old services are
available, then change what people see and what maintainers build. Move the release source before relying on it for the
upgrade. Finish by showing that the same fleet can do new work. The six epics total **77 relative points** on a 1, 2, 3,
5, 8, 13, 20 scale.

## Epics

**1. client-adoption** (20)

[Stage the Rust clients locally](./client-adoption/sequence.md). An operator can submit work with `winter hub`, and a
worker can finish it with `winter runner`, including the hooks the harness runs for it. Record which older assignments
still need the Blizzard commands. Prove the switch in isolation, then, still on the original Blizzard services, drain
hosts and activate the updated hooks and a hold that stops the hub from starting scheduled work or writing to the forge
while instructions change. Then deprecate the Python clients; a separately authorized breaking release, outside every
epic, removes them one minor later.

- Check first: `epic:fleet-cli-parity` covers the live calls and `epic:cli-context` supplies the guidance for each
  installed role. Where the native target differs, obtain staged builds from `epic:fleet-cli-release` before the
  repository moves. Confirm what the worker actually runs outside an interactive shell.

**2. product-identity** (8)

The [board, help and operator guidance](./product-identity/sequence.md) can now recommend commands the reader has. The
operator should recognize Winter Fleet even on a loading screen, while a project the operator named Blizzard keeps its
name.

- Depends on: client-adoption, for the commands available on participating machines.

**3. python-package** (8)

[Move the distribution, imports and build references together](./python-package/sequence.md). Compare the wheel and the
image with the previous build while the service entry points and configuration still behave the same way. That isolates
packaging mistakes from the operational changes that follow.

- Depends on: client-adoption, so moving the Python package does not change how agents call live services.
- Check first: the separately authorized release removing the deprecated Python clients, which no epic owns, has
  shipped, so the move never carries them.

**4. service-runtime** (20)

Give the operator a way to [start a stopped service and repair its store](./service-runtime/sequence.md) without
confusing those actions with commands sent to a running daemon. Carry the settings and credentials through both ends of
each call. The release that ships the renamed services also renames traces in one break. The operator can now rehearse
the upgrade without waiting for a breaking release to remove old spellings.

- Depends on: python-package, for the distribution that owns the local executables.

**5. repository-migration** (13)

Rehearse the release from staged artifacts. [Transfer the existing repository](./repository-migration/sequence.md) to
`c5xlabs/winter-fleet`, reconcile its work sources and publish a candidate from the new address. Check both official
client installs and verify the prior build is still available before changing the deployment.

- Depends on: client-adoption, for the writer hold during transfer; product-identity, for current release guidance;
  python-package, for the renamed distribution the release inventory and verifier check; service-runtime, for the
  installable services.
- Check first: `epic:fleet-cli-release` proves both clients on a public Blizzard release through
  `epic:platform/component-install`. Resolve all pending promotions before transfer. The first official install without
  overrides follows publication at the new address.

**6. fleet-cutover** (8)

[Rehearse recovery](./fleet-cutover/sequence.md), drain the fleet and move the hub and hosts together. Verify their
identities while work is still paused. Restore availability one runner at a time and follow the first queued job to its
evidence. Once new work can start, account for its effects before restoring an earlier snapshot.

- Depends on: client-adoption, for outstanding assignments and the working agent flow; service-runtime, for the host
  settings map; repository-migration, for the verified release and work sources.
- Check first: every host is accounted for, and the prior build and its data can be restored together.

## Story map

```mermaid
flowchart TD
  E1["1. Client adoption (20)"]
  E2["2. Product identity (8)"]
  E3["3. Python package (8)"]
  E4["4. Service runtime (20)"]
  E5["5. Repository migration (13)"]
  E6["6. Fleet cutover (8)"]
  E1 --> E2
  E1 --> E3
  %% Keep independent entries in reading order without adding a prerequisite.
  E2 ~~~ E3
  E3 --> E4
  E1 --> E5
  E2 --> E5
  E3 --> E5
  E4 --> E5
  E1 --> E6
  E4 --> E6
  E5 --> E6
```

Product identity can proceed alongside the Python package and service work once clients have switched.
