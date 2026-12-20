---
epic: winter-rebrand/fleet-cutover
refinement: final
status: ready
---

# Move the existing fleet in one maintenance window

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

A renamed service can start successfully against an empty directory. A green health check alone cannot tell the operator
whether the original work and credentials are present or whether a second host is about to claim work.

## The outcome

The operator rehearses the upgrade and recovery, drains the fleet, moves the existing installation and verifies its
identity before admitting work. The operator restores each runner's previous availability and follows the first queued
job through to its evidence. If a check fails, the operator can tell whether restoring the previous snapshot is still
safe or whether new work must be reconciled first.

## Depends on

- `epic:winter-rebrand/client-adoption` for the known working agent workflow.
- `epic:winter-rebrand/automation-hold` for the writer hold and the inventory of old assignments.
- `epic:winter-rebrand/service-runtime` for the service and settings map.
- `epic:winter-rebrand/repository-migration` for the verified release and reconciled work sources.
