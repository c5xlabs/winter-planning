# Fleet cutover specification

For `epic:winter-rebrand/fleet-cutover`.

## System

`product:upgrade-plan`, `engineering:recovery-set`: one operator journal outside the restored volumes identifies the
window, prior and target [builds](../repository-migration/spec.md#flows), owners, protected backup locations, checksums,
prior availability and observed effects. Record paths and key ids, never values or credential-bearing URLs.

| Owner            | Required inventory                                                                                                                                                                                                                                                                                                                                                                     |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Deployment owner | Effective Compose project and mounts, `deploy/release.env`, image digest, `.env` hold, bind files, `hub.env`, updater and shipping timers, trace collectors and the saved trace queries, boards and triggers the [trace rename](../service-runtime/spec.md#interfaces) breaks. Hosted `blizzard_hub-data` uses SQLite; reference Compose can use Postgres. Inspect actual connections. |
| Hub operator     | Tenant and project ids, sources, repositories, graph pins, ordered queues, held routes, pauses, history and artifact digests. Include every registered host and runner, across projects.                                                                                                                                                                                               |
| Each host owner  | Host id, root, unit and drop-ins, installed wheel and dependency hashes, worker files, workspaces, environment bindings, runner ids, hub and local pause facts and reasons. Names repeat across hosts.                                                                                                                                                                                 |
| Repository owner | Direct destination, [binding revisions and access](../repository-migration/spec.md#interfaces), pending deliveries and outstanding owner actions.                                                                                                                                                                                                                                      |

Apply the [settings map](../service-runtime/spec.md#interfaces) under `decision:winter-rebrand/runtime-names` and
`decision:winter-rebrand/infra-names`. Rehearse both directions on isolated copies with disposable credentials, isolated
workspaces and no production egress. Include one eligible queued job, a paused runner, an interrupted restore and a
failure after the first claim. Missing access, backup, rollback artifact, unreachable host or
[unresolved assignment](../automation-hold/spec.md#data) blocks the window.

For each operator, automation account and worker environment, journal the
[effective client](../../../delivered/winter-rebrand/client-adoption/spec.md#system): role, target, version, binary
digest, cache location and winning selection file including any inherited workspace pin. Back up the original selection
or its absence. Preinstall the verified candidate in a distinct version entry in the caller's actual cache before
downtime; retain prior bytes. If a staged build occupies the same version and target with different bytes, use a
separate cache reachable by that caller or postpone. Never overwrite a selected entry. Installation alone does not
select the release.

## Domain

```text
open → fencing → draining → stopped → verifying → reopening one runner at a time → open
                         ↘ postpone            ↘ on uncertainty: pause and reconcile
pause record = host id, runner id, previous hub and local states, reasons, changes made for this window
```

`engineering:admission-gate`: use the two existing per-runner pauses. The hub blocks new claims. The host blocks new
processes, including resumes and judges. Neither stops an executing worker. Record both states before changing either.
From fencing until the comparison passes, reload Caddy with a window site that proxies only requests from the window
operator's and the inventoried hosts' addresses (`remote_ip`) and refuses the rest, leaving the hub container alone; no
hub role excludes another administrator. Host tokens can add runners under their own host, so only the window operator
runs host commands for the window. Reopening restores the journalled site.

| State     | Operator check                                                                                                                                               |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Draining  | Every runner has acknowledged both pauses. Account for racing claims and allow existing processes to exit. A parked lease is distinct from a running worker. |
| Verifying | Both pauses persist across service restart. Confirm the stored local pause before starting each host and compare live reports afterwards.                    |
| Reopening | Clearing either pause can permit work. Journal the transition before the first clear. Record all claims, resumes and effects, even if a command times out.   |

Pauses do not stop hub automation. Require the [writer hold](../automation-hold/spec.md#domain) on the prior, target and
recovery builds. Keep its control directory outside restored volumes. Verify the generation and current process after
each start. Any new durable work, including unexpected boot reconciliation, requires reconciliation before restoration,
even before a runner resumes.

## Flows

`product:in-place-cutover`: use [service operations](../service-runtime/spec.md#system) under
`decision:winter-rebrand/service-names`. The window covers every host under `decision:winter-rebrand/compatibility`.

```text
fencing   record original modes; freeze outside writers, deployments and scheduled shippers
          winter hub runner pause <id> for new claims; winter runner pause --dir <root> --runner <id> on each host
          await both brakes, completion of in-flight ticks and reconciliation of racing claims on every host
          request writer hold, wait for active turns and acknowledgement, then restrict forge egress
draining  keep daemons ticking; observe winter runner status, held leases, worker/judge/shell processes,
          takeovers and outbound submissions until no live invocation or unacknowledged work remains
          retain parked leases, sessions and worktrees; list their ids separately from running processes
          deadline or ambiguous state → postpone; no chunk pause, shutdown signal or forced retry to drain
          confirm the same hold and zero active turns again after final submissions
stopped   stop host units, then hub; exclude other writers; seal the recovery set
          restore-test that exact set offline and match the stopped stores to their sealed fingerprints
          switch caller selections (and cache roots if required) before applying renamed settings
          verify target, version and digest from each real caller directory with its actual environment
verifying verify existing mounts before migration; start hub, confirm hub pauses, then migrate and check each host
          before starting its single unit; no init, enrolment or packaged graph sync
```

A shadowing workspace pin, unreachable cache or mismatched binary blocks the settings switch. Require the owner to
resolve any conflicting pin. On pre-effect rollback restore prior cache roots, selections and settings together; verify
in the same environments before restarting the previous services. Repeat the client checks after startup from the
effective hook environment before reopening.

On postponement before stopping, keep the original processes and reconcile pending writes. Restore prior network access,
release only a window-owned hold, then remove only temporary pauses and restore previously active timers and jobs. A
lost acknowledgement or unknown owner keeps the affected control closed pending reconciliation.

For a stopped hosted hub, use a dedicated Compose override, not the normal installer or first-bring-up path. Merge the
target pin from the unmerged `deploy/release.env` change [repository migration](../repository-migration/spec.md#flows)
prepared, then resolve `release.env` then `.env`, refuse an unresolved image hold, verify the pinned digest and
signature and retain the original project and explicitly named external data volume. Render and compare mounts and the
control directory against the [upgrade inventory](../service-runtime/spec.md#flows). Override the hosted `mkdir`
entrypoint itself: run a one-off migration with the pinned executable and no dependencies, then recreate only the hub
with explicit `host`, the same mounts and hold. Never start the prior image with new settings. On restore use the prior
digest, settings and command map together.

Persist the override in the managed updater service environment (`BLIZZARD_UPDATE_COMPOSE_OVERRIDE_FILE`) and use the
same configuration for manual recreations. Require it on every managed run. Before restoring the timer, render Compose
as the updater and verify the image, external volume, protected control mount, inventory guard and explicit startup
command. A missing override or drift stops recreation before replacing the running container. On subsequent upgrades
take a fresh stopped-store fingerprint. Recheck the hold and inventory on every new boot.

Compare `/api/health` and `/api/ready` with the pin and store revisions. Match `GET /api/host/runners` to fresh
`winter hub runner-host get` reports and `runner list` standing, including identities, bindings and both brakes. Under
`decision:winter-rebrand/instance-name`, check the rendered `public_url` and Caddy site address, then from each operator
environment read through its existing saved session without a new login and complete one fresh `winter hub login`
through the same callback. Compare the hub inventory to the drained snapshot. A missing report, empty volume, stale
binary, second owner, rejected session, failed sign-in or unexplained change keeps admission closed.

On deliberate reopen, record the recovery boundary, restore controlled network access, verify forge access and release
the window-owned writer hold. Account for deferred passes and turns. Clear only window-owned pauses with
`winter hub runner resume` and `winter runner start`. Preserve original pauses and any new independent reason to stay
paused. Start with one previously available runner. Follow the first queued chunk through `winter hub chunk get` and the
[worker flow](../../../delivered/winter-rebrand/client-adoption/spec.md#flows). Compare route, attempts and published
outputs. The rehearsal controls eligibility through fixture data; a live runner may claim more than one job. Never rely
on queue order to restrict it. If the live queue is empty, check the first subsequent job. Restore the remaining runners
after identity checks and external writers after access checks.

On any failure during or after reopening, suspend upstream jobs and timers, reload the window site, reapply both runner
pauses and request a fresh writer hold immediately. Restrict forge egress and account for every effect since release,
including interrupted turns, scheduled work and racing claims. Treat these as uncertain until reconciled. Require both
pause acknowledgements and confirmation of the new hold generation from the current process before continuing. An
unreachable writer or lost reply keeps access closed and rules out automatic restoration.

## Data

`product:restore-or-resume`, `engineering:recovery-boundary`: capture stopped SQLite roots with sidecars or consistent
Postgres dumps plus mounted files. Include `data/auth/{signing-keys,secret-keys}`, each `data/host.db` and
`data/secret-keys`, external key generations, settings, sessions and deployment files. Restore-test the set together.
Keep original permissions. During the live window, restore the **final sealed set** to isolated storage with network and
service startup disabled. Verify the manifest, [store fingerprints](../service-runtime/spec.md#flows), revisions, ids,
work and decryption with the matching keys. Record the set id and result in the journal. A failed or incomplete restore
blocks migration and keeps admission closed. A prior fixture drill cannot authorize this set.

| Observation since snapshot                              | Recovery                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Only expected installation and contact changes          | With ingress, egress, timers and supervisors fenced, restore prior host builds and roots, then hub digest and state from the same set. Compare offline before boot, then verify identities under saved brakes. Keep delivery isolated until current forge bindings work. Resume only by explicit operator action. |
| Any new work, possible claim, resume or external effect | Close admission and reapply brakes. Preserve current stores and journal. Reconcile chunk, route, lease, epoch, attempts, artifacts, pending submissions, PRs and forge writes before forward repair or a reviewed recovery. Never replay or overwrite by default.                                                 |
| Interrupted restore or uncertain effects                | Keep starts blocked. Compare actual hashes, revisions, owners and effects to the journal before continuing. Never mix recovery points, assume the transfer reversed or reopen on health alone.                                                                                                                    |
