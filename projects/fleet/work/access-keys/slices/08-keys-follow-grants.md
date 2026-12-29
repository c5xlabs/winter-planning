---
name: keys-follow-grants
external: github:c5xlabs/winter-fleet#3154
depends-on:
  - key-routes
code:
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers.change
---

# Keys follow roles, identities, and memberships

Makes a live key count wherever a role, an identity, or a membership changes. Delivers the key's part of
`product:access-model/role-replacement`, `engineering:access-model/role-move-atomic`, and the removal half of
`product:key-bounded-by-person` ([Data](../spec.md#data)).

## Change

- Ending a membership revokes the person's keys in that tenant, cause `member-removed`, in the same transaction.
- A live key counts as holding its role: it moves with the role, is judged by its own reach, and stops the role's
  removal. It shows in the role's holders.
- A live key counts as using its identity, shows in the identity's `used_by`, and stops its removal.

## Acceptance

- Removing a member ends their keys in that tenant alone, and inviting them back leaves those keys ended
  (`blizzard:component-test-scoped`).
- Moving a role moves its keys, each area unchanged. When one holder is refused, no key moves
  (`blizzard:component-test-scoped`).
- Removing a role or an identity that a live key uses is refused, naming the key. An expired or ended key stops neither
  (`blizzard:component-test-scoped`).
- A role move made with a key that holds the role is refused as `OwnGrant` (`blizzard:unit-test-scoped`).
- A creation that races its person's removal leaves no live key (`blizzard:postgres-uow-concurrency`).
