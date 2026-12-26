---
name: named-lease
external: github:c5xlabs/winter-fleet#3085
code:
  - blizzard/src/winter_fleet/hub/domain/kernel/locks.py::LockNamespace
---

# A named lease

Adds a lease that gives a named thing at most one holder at a time, with a version that rises at each take. Delivers
`engineering:named-lease`, the base of `product:exclusive-role`. Spec [wakes.md](../spec/wakes.md#the-lease) and the
`named_leases` table in [surfaces.md](../spec/surfaces.md#data). Nothing calls it yet, so it needs no flag.

## Change

- `hub/domain/leases/` adds `INamedLeases` with `take`, `renew`, `release`, and `holds`, over one row per name under a
  keyed lock of its own.
- Expiry is judged on every call. A stale `release` does nothing, and a stale `renew` answers `Lost`.
- The name is opaque: the module names no sentinel. Chunk claims keep their own lease
  (`engineering:chunk-claims-unchanged`).

## Acceptance

- Two callers that take one free name at once: one is answered `Held`, the other `None`, on both databases
  (`blizzard:component-test-scoped`, `blizzard:postgres-uow-concurrency`).
- Once `expires_at` has passed, `holds` and `renew` refuse the old version even when nobody else has taken the name, and
  the next take answers a higher version (`blizzard:component-test-scoped`).
- The revision migrates up and down (`blizzard:store-contract`, `blizzard:unit-test-scoped`).
- Nothing in the chunk claim path imports the module (`blizzard:import-boundaries`).
