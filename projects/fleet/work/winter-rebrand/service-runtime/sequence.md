# Name and operate the Winter services: sequence

Operators already run the services with `winter-fleet`, while the settings behind it still carry the old name. The work
accounts for every local operation in `winter-fleet hub` or `winter-fleet runner`, teaches each producer and reader the
Winter settings, and proves the upgrade with each supported spelling. The five slices total **15 relative points** on a
1, 2, 3, 5, 8, 13, 20 scale.

## Slices

### A. Local commands

Every local operation needs an owner before the updater relies on the new command alone.

**1. local-commands** (5)

Give each maintenance operation a home, including local harness drivers and a way to check hub configuration without
starting the server. Preserve the clients' existing meanings.

- Depends on: `epic:winter-rebrand/python-package` for the distribution that owns the scripts.

**2. updater-commands** (2)

The deployment updater in the infrastructure repository probes and downgrades a hub image through its Python executable.
It learns to call each image's own command, so it can move between the previous release and the renamed one.

- Depends on: local-commands, for the candidate image's service entry points.

---

### B. Settings and identity

Each side of a call learns the Winter names before anything writes them. These slices need only the renamed package, so
they run beside block A.

**3. settings-resolution** (3)

Teach hosts, Compose, the image and both clients to read the approved settings, and detect conflicts before a process
contacts the wrong hub or opens a different store.

- Depends on: `epic:winter-rebrand/python-package` for the renamed service code.

**4. worker-identity** (3)

The runner hands each worker its identity through environment variables and headers. Inject and accept both spellings,
and keep every filter matching the identity names rather than the shared `WR_` prefix.

- Depends on: `epic:winter-rebrand/python-package` for the renamed service code.

---

### C. Upgrade in place

With commands and settings in place, both supported paths can be proved end to end.

**5. upgrade-evidence** (2)

Check both supported paths and publish the mapping. Leave withdrawal of old names to a later release.

- Depends on: local-commands and settings-resolution for the commands and settings both legs start with, and
  worker-identity for the worker call both legs must keep.

## Story map

```mermaid
flowchart TD
  subgraph A["A. Local commands"]
    direction TB
    S1["1. Local commands (5)"]
    S2["2. Updater commands (2)"]
    S1 --> S2
  end
  subgraph B["B. Settings and identity"]
    direction TB
    S3["3. Settings resolution (3)"]
    S4["4. Worker identity (3)"]
    S3 ~~~ S4
  end
  subgraph C["C. Upgrade in place"]
    direction TB
    S5["5. Upgrade evidence (2)"]
  end
  %% Hidden links stack independent blocks and entries in reading order.
  A ~~~ B
  A --> C
  B --> C
```

Blocks A and B can run at the same time.
