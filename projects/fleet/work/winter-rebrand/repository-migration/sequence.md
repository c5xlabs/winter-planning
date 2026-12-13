# Move the repository and distribution to Winter Fleet: sequence

The repository supplies work as well as releases. Record both kinds of identity and rehearse publication while the
original address still works. After transfer, check the existing work and install from the new address before changing
any deployment. The four slices total **13 relative points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. transfer-inventory** (2)

Record which repository, issues, releases and checkouts must survive. Assign each change to the person or automation
that can make it.

- Decide first: which companion addresses change under `decision:winter-rebrand/companion-names`.

**2. release-rehearsal** (3)

Build all artifacts from one revision without publishing. Check the signing identity the updater will expect and retain
the previous build while access to its registry is known to work.

- Depends on: `epic:winter-rebrand/product-identity` for release guidance, `epic:winter-rebrand/service-runtime` for the
  services and `epic:fleet-cli-release` for the verified public Blizzard cut and both clients' install evidence.

**3. transfer-bindings** (5)

The repository owners move the existing project. Reconnect its work sources, stored runner workspaces and checkouts.
Verify a new acquisition and the original issue's work before resuming automation.

- Depends on: transfer-inventory for the before-and-after comparison and release-rehearsal for publication and recovery
  checks before transfer.
- Check first: confirm all candidate promotions are complete or explicitly set aside on every release line.

**4. official-install** (3)

Publish a candidate at the verified destination. Install each role independently and check the release against the
deployment references for the maintenance window. The existing fleet must run the candidate before stable promotion.

- Depends on: transfer-bindings for the verified destination and `epic:platform/component-install` for official
  downloads.

## Story map

```mermaid
flowchart TD
  S1["1. Transfer inventory (2)"]
  S2["2. Release rehearsal (3)"]
  S3["3. Transfer bindings (5)"]
  S4["4. Official install (3)"]
  %% Stack independent preparations in reading order.
  S1 ~~~ S2
  S1 --> S3
  S2 --> S3
  S3 --> S4
```

The inventory and local rehearsal can proceed in parallel.
