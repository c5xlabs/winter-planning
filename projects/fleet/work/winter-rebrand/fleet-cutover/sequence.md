# Move the existing fleet in one maintenance window: sequence

A healthy service can be looking at an empty store. Identify the installation and prove it can be restored before
stopping it. Then check the live identities before letting runners work again. The three slices total **8 relative
points** on a 1, 2, 3, 5, 8, 13, 20 scale.

## Slices

**1. recovery-inventory** (2)

Record the actual mounts, keys, builds, runner pauses and trace consumers, and which settings change. Check that every
owner can recover what they manage.

- Depends on: `epic:winter-rebrand/client-adoption` for outstanding assignments, `epic:winter-rebrand/service-runtime`
  for the settings map and `epic:winter-rebrand/repository-migration` for the release and prior artifacts.

**2. recovery-drill** (3)

Rehearse the switch on an isolated copy. Fail once before reopening and once after a job starts so the operator can see
when restoring a snapshot would lose work.

- Depends on: recovery-inventory for a complete recovery point.

**3. operator-window** (3)

Restore the final backup in isolation before migrating. Select the published clients before changing settings. Move the
hub and all hosts together. Compare the fleet and operator sign-in at the same hub address while it is paused, then
restore availability one runner at a time and check the first job.

- Depends on: recovery-drill for evidence that the upgrade and recovery procedures work.
- Check first: every host is reachable and the saved build and data still match the rehearsed installation.

## Story map

```mermaid
flowchart TD
  S1["1. Recovery inventory (2)"]
  S2["2. Recovery drill (3)"]
  S3["3. Operator window (3)"]
  S1 --> S2
  S2 --> S3
```

Owners can inventory their hosts in parallel, but the drill and the live window run in order.
