---
name: operator-window
depends-on:
  - recovery-drill
---

# Run the coordinated maintenance window

Apply the [live procedure](../spec.md#flows) and [recovery boundary](../spec.md#data) for `product:in-place-cutover`,
`product:restore-or-resume`, `engineering:admission-gate` and `engineering:recovery-boundary` under
`decision:winter-rebrand/service-names` and `decision:winter-rebrand/instance-name`.

## Change

- Publish the rehearsed operator procedure. During the scheduled window, refresh the journal, pause claims and local
  starts, reload Caddy with the window site and run host commands only as the window operator, drain active work, stop
  services and seal the final recovery set. Restore-test it offline before any migration. Postpone on uncertain state.
- Select and verify released clients before changing settings. Merge the target pin from repository migration's unmerged
  `deploy/release.env` change and apply it through the dedicated Compose override. Switch service builds, verify mounts,
  migrate and start in order. Compare identity, work and the retained hub address before clearing temporary pauses.
  Record new effects, reconcile delivery access and follow the first queued job.
- Extend `blizzard-infra:prod-procedures` beyond the hosted hub to cover every host, writer acknowledgement, drain,
  postponement, the window site, the merged pin, the persistent updater override and first-job evidence. Include
  reloading the window site, reacquiring the writer hold, suspending jobs and restricting writes after a failed
  reopening.

## Acceptance

- `blizzard-infra:prod-procedures` records the final set id, isolated restore, fingerprint, identity and decryption
  checks before migration. Missing evidence or failure leaves admission closed and the original stores unmigrated.
- `blizzard-infra:prod-procedures` records, before reopening, a registration or administration request from outside the
  window site refused, and the journalled site restored at reopen.
- `blizzard-infra:prod-procedures` verifies effective builds, stores, runner identities, prior pauses, queue, history,
  artifacts and permissions against the journal before reopening. Include the merged pin's verified digest and
  signature, and the selected executable and digest in each operator, automation and worker-hook environment. Verify the
  updater's effective override before restoring its timer.
- `blizzard-infra:prod-procedures` records the rendered `public_url` and Caddy site address, a read through each
  operator environment's existing saved session without a new login and one fresh `winter hub login` through the same
  callback. A rejected session or failed sign-in keeps admission closed.
- `blizzard-infra:prod-procedures` records the first job's route and output without re-enrolment or duplicate work. A
  failure records the recovery path, renewed hold generation, external restrictions and runner pauses. Reconcile all
  intervening effects before proceeding.
