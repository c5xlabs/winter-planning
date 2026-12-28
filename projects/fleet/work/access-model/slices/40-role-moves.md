---
name: role-moves
external: github:c5xlabs/winter-fleet#3129
depends-on:
  - area-grants
  - roles-and-identities
  - invitation-grants
---

# Moving everyone off a role

Moves everything that holds one role to another in a single transaction, and removes a role nothing holds. It delivers
`product:role-replacement` and `engineering:role-move-atomic` from `move_role` and `remove_role` in
[reach.md](../spec/reach.md) §Granting. Both routes are behind `project-access`. `epic:access-keys` adds keys to the
holders.

## Change

- `POST /roles/{id}/moves` rewrites every grant of a person or an identity and every live invitation, each in its own
  area. Any refusal leaves all of them and names each refused holder with its reason.
- `DELETE /roles/{id}` removes an unused role, and otherwise answers 409 naming everything that holds it. `admin` cannot
  be removed.
- Both end the streams of everyone whose reach changed.

## Acceptance

- A holder of `gardener` in `winter` is a `contributor` in `winter` afterwards, an unaccepted invitation admits with the
  new role, and `gardener` can then be removed. Verify with `blizzard:component-test-scoped`.
- A move that includes the actor's own grant, or a holder the actor may not change, writes nothing and names which and
  why. Verify with `blizzard:component-test-scoped`.
- Removing a role held by a member and an identity is refused, naming both. Verify with
  `blizzard:component-test-scoped`.
- After `contributor` is removed, a released client that grants it is refused, and no role can take the name. Verify
  with `blizzard:component-test-scoped`.
- A grant made while a move runs ends on neither a removed role nor a lost one. Verify with
  `blizzard:postgres-uow-concurrency`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
