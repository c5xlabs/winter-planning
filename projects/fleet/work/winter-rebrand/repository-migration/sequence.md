# Move the repository and distribution to Winter Fleet: sequence

The repository supplies work as well as releases. Record both kinds of identity and rehearse publication while the
original address still works. After transfer, check the existing work and install from the new address before changing
any deployment. The five slices total **15 relative points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. transfer-inventory** (2)

Record which repository, issues, releases and checkouts must survive. Assign each change to the person or automation
that can make it.

**2. release-rehearsal** (3)

Build all artifacts from one revision without publishing. Check each release against its original publisher and retain
the previous build while access to its registry is known to work.

- Depends on: `epic:winter-rebrand/product-identity` for release guidance, `epic:winter-rebrand/python-package` for the
  distribution-aware inventory and verifier, `epic:winter-rebrand/service-runtime` for the services and
  `epic:fleet-cli-release` for the verified public Blizzard cut and both clients' install evidence.

**3. updater-signer** (2)

The deployment updater only trusts hub images signed by the original repository. Teach it to accept the new hub image
from the new repository's release workflow while keeping the prior pin's original signer for recovery. No pin moves.

**4. transfer-bindings** (5)

The repository owners move the existing project. Reconnect its work sources, stored runner workspaces and checkouts.
Verify a new acquisition and the original issue's work before resuming automation.

- Depends on: transfer-inventory for the before-and-after comparison, release-rehearsal for publication and recovery
  checks before transfer and `epic:winter-rebrand/automation-hold` for the writer hold.
- Check first: confirm all candidate promotions are complete or explicitly set aside on every release line.

**5. official-install** (3)

Switch the hub image to its new name, then publish a candidate at the verified destination. Install each role
independently and prepare, without merging, the deployment pin the maintenance window applies.

- Depends on: transfer-bindings for the verified destination, updater-signer for pins the updater accepts and
  `epic:platform/component-install` for official downloads.

## Story map

```mermaid
flowchart TD
  S1["1. Transfer inventory (2)"]
  S2["2. Release rehearsal (3)"]
  S3["3. Updater signer (2)"]
  S4["4. Transfer bindings (5)"]
  S5["5. Official install (3)"]
  %% Stack independent preparations in reading order.
  S1 ~~~ S2
  S2 ~~~ S3
  S1 --> S4
  S2 --> S4
  S4 --> S5
  S3 --> S5
```

The inventory, local rehearsal and updater signer can proceed in parallel.
