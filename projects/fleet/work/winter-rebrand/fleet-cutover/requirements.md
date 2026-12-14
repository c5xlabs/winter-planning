# Existing fleet cutover

For `epic:winter-rebrand/fleet-cutover`.

## Prepare an upgrade that can be reversed (product:upgrade-plan)

An operator can decide whether to start the maintenance window using a rehearsal and an inventory of the hub and every
host. `decision:winter-rebrand/runtime-names` and `decision:winter-rebrand/infra-names` govern the configuration map.

Acceptance:

- Before downtime the operator knows which builds to keep, which files, keys and stores to back up, which settings and
  paths change and which remain in place. The plan identifies any action requiring a repository or host owner, and the
  saved trace queries, boards and alerts that `decision:winter-rebrand/trace-break` leaves without data.
- On an isolated copy the operator can complete an upgrade and restore the previous build and data. A missing backup,
  unresolved old assignment or unreachable host is a reason to postpone.

## Move the fleet together (product:in-place-cutover)

Under `decision:winter-rebrand/compatibility` and `decision:winter-rebrand/service-names`, the operator can pause
admission, drain active sessions and switch the hub and all hosts during one planned outage.

Acceptance:

- No new work starts during the drain. The operator sees remaining active work and can postpone without silently
  terminating or duplicating a session.
- Before reopening, the operator sees the expected projects, runner registrations, queue, paused work, history and
  artifacts. Existing operator sessions, a fresh sign-in and each host reach the same hub address under their existing
  identities without re-enrolment, under `decision:winter-rebrand/instance-name`.
- Operators, automation and worker hooks actually use the verified published clients before relying on renamed settings.
  Recovery restores their earlier selections alongside the corresponding services.
- The operator can restore service one runner at a time and follow the first queued job through the same Winter commands
  to its evidence without duplicate execution. Previously paused runners stay paused.

## Recover without losing new work (product:restore-or-resume)

An operator can distinguish the point where restoring a previous snapshot is safe from the point where new work must be
reconciled first.

Acceptance:

- If a check fails before any new work or external effect, the operator can restore the saved builds, settings and
  state, verify the original fleet and deliberately resume. A failed restore leaves admission closed.
- Once work or external effects are possible, a failure stops further starts. The operator can locate new attempts,
  artifacts and external effects before deciding how to recover; no instruction discards them by blindly restoring an
  old snapshot.
