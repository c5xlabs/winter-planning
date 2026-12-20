---
name: recovery-drill
depends-on:
  - recovery-inventory
---

# Rehearse the two recovery paths

Exercise the [pause states](../spec.md#domain), [restart](../spec.md#flows) and [recovery rules](../spec.md#data) for
`product:upgrade-plan`, `product:in-place-cutover`, `product:restore-or-resume`, `engineering:recovery-set`,
`engineering:admission-gate` and `engineering:recovery-boundary` under `decision:winter-rebrand/compatibility`.

## Change

- Extend the isolated drill with disposable credentials, one eligible job, a pre-existing pause and a parked lease.
  Verify both pauses across restarts and compare identities independently of health.
- Include a racing claim, running worker, due cadence and pending delivery. Exercise both a successful drain and a
  timeout. Rehearse the stopped-to-target Compose override, including an image hold and changed mount.
- Exercise a failed check before admission, an interrupted restore and a failure after new work starts. Reconcile
  effects against the journal without assuming the repository moved back.
- Apply the window Caddy site at fencing, reload it after a failure past release and restore the journalled site at
  reopen.
- Recreate the hub through the actual updater after restoring its timer, with the schedules off, in the isolated drill.
  Repeat with a missing override. Fail separately after releasing automation while a delivery is in flight.

## Acceptance

- `blizzard-infra:fleet-recovery` catches a stale workspace selection despite successful installation. Verify published
  clients before settings change and prior versions, digests and selection sources after rollback.
- `blizzard-infra:fleet-recovery` blocks admission on an empty mount, stale build, duplicate unit, disconnected host or
  changed identity. A successful run executes the fixture once and preserves the independent pause.
- `blizzard-infra:fleet-recovery` shows that from fencing until reopen a runner or host registration or an
  administration change from outside the window site's addresses is refused while the window operator's succeeds, and
  that reopen restores the original site.
- `blizzard-infra:fleet-recovery` restores one consistent set, verifies decryption and keeps starts blocked on an
  interruption. A possible claim or external write requires reconciliation instead of snapshot replacement.
- `blizzard-infra:fleet-recovery` postpones without killing or replaying the worker and restores only temporary
  controls. In the successful run no earlier image starts, no cadence or delivery fires while the schedules are off, and
  restoring them starts work once. Unexpected boot effects require reconciliation.
- `blizzard-infra:fleet-recovery` checks the recreated hub's explicit command, inventory guard and mounts. A missing
  override prevents replacement. Failure after release stops upstream jobs and external writes, restores both pauses and
  blocks further release until the pending effect is reconciled and the schedules are confirmed off.
