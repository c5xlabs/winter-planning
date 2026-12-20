# Fleet cutover engineering requirements

For `epic:winter-rebrand/fleet-cutover`.

## Capture a consistent recovery point (engineering:recovery-set)

For `product:upgrade-plan` and `product:in-place-cutover`, bind the drained fleet's stores, keys, settings, deployment
references and prior availability to the same recovery point. Rehearse with isolated fixtures and disposable
credentials.

Acceptance:

- Identify the actual mounted volumes, configured database backend, registry and host directories. Check that the final
  sealed backups restore together before migration, including signing and sealing keys, without exposing secrets in
  evidence.
- Detect a missing member of the recovery set, an unexpected active writer, insufficient access or an unavailable
  rollback build before allowing the switch.
- Preserve each caller's effective selection, source, target and binary digest. Verify the published selections before
  the settings change and the previous selections on rollback, including workspace overrides.

## Verify identity before admission (engineering:admission-gate)

For `product:in-place-cutover`, keep work fenced across restarts until the operator compares the expected and observed
fleet. Apply `engineering:identity-boundary` to host and store selection.

Acceptance:

- A fresh empty volume, changed host identity, stale build or duplicate supervisor fails the comparison even when health
  checks pass. A disconnected host cannot take an unverified lease.
- From fencing until the comparison passes, only the window operator can register a runner or host or change hub
  administration; an attempt by anyone else is refused.
- In isolation, queue one eligible job and leave another runner intentionally paused. Verify no starts before the
  operator reopens admission, one execution afterwards and preservation of the original pause.

## Bound rollback by effects (engineering:recovery-boundary)

For `product:restore-or-resume`, distinguish pre-admission restoration from recovery after any new durable work or
external effect. Account for the repository transfer independently of the installation rollback.

Acceptance:

- Exercise failure before reopen, interrupted restoration and failure after the controlled job starts. Resuming the
  procedure first checks actual state and never repeats an irreversible action by default.
- A failure after automation resumes requires the schedules off again, external write restrictions and each runner's hub
  and host pauses, all freshly confirmed. Account for intervening effects before any further release.
- Restoring the old build does not assume the forge transfer was reversed. Verify work-source mappings and access before
  resuming or keep delivery disabled.
