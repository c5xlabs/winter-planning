---
name: key-record
external: github:c5xlabs/winter-fleet#3136
code:
  - blizzard/src/winter_fleet/hub/store/internal/hub_scoped_credentials.py::CredentialReads
  - blizzard/src/winter_fleet/hub/auth/hashing.py::SessionId
---

# Key record and its rules

Adds the token, the key, the pure rules over them, and the `access_keys` table ([Domain](../spec.md#domain),
[Data](../spec.md#data)), with nothing calling them yet. Delivers `engineering:key-recognizable` and the stored half of
`engineering:key-hashed-at-rest`, and holds the rule of `product:key-bounded-by-person`. Its prefix is
`decision:credential-prefixes`. `Reach`, `Role`, and `Principal` are [access-model's](../../access-model/spec/reach.md),
as are its roles and identities, the parts it builds on (`decision:epics-build-on-parts`).

## Change

- `hub/auth/keys.py` adds `KeyToken`, `AccessKey`, `ActsAs`, `reach_of`, and `creation_refusal`.
- One revision adds `access_keys`, `reach: tenant`, with the read and write repositories. The lookup by hash joins the
  credential reads of `HubScopedReads`, the tenant not being known yet.
- No route, gate, or command reads or writes a key.

## Acceptance

- A minted value matches the documented pattern, its checksum verifies, and an altered one does not
  (`blizzard:unit-test-scoped`).
- `reach_of` yields the overlap with the person for both kinds, for a reach wider than the person's and for a narrower
  one, and nothing when the identity is missing (`blizzard:unit-test-scoped`).
- Each refusal of `creation_refusal` has a case that meets it and one that just misses it. `LifetimeTooLong` is judged
  at 365 days and at a lower tenant limit, and `BeyondPerson` ignores a verb that does not count in the area
  (`blizzard:unit-test-scoped`).
- A stored key is found by its hash across tenants, and no column holds the value. A duplicate hash is refused
  (`blizzard:component-test-scoped`).
- The revision walks up and down (`blizzard:component-test-scoped`), and the store documents match
  (`blizzard:store-contract`).
