---
name: key-routes
external: github:c5xlabs/winter-fleet#3141
depends-on:
  - attribute-key-acts
code:
  - blizzard/src/winter_fleet/hub/app.py::create_app
  - blizzard/src/winter_fleet/hub/api/problems.py::permission_required_problem
---

# Create, list, and revoke a key

Adds the five routes of [Managing keys](../spec.md#managing-keys). Delivers the hub's part of `product:named-keys`,
`product:people-create-keys`, `product:key-expiry`, and `product:key-oversight`, shaped by
`decision:access-keys/people-create-keys` and `decision:access-keys/longest-lifetime`.

## Change

- `POST /api/keys` judges `creation_refusal` and writes in one identity unit, and gives the value in its 201 alone.
  `replaces` lets a new key take a live one's name.
- `GET /api/keys/choices`, `GET /api/keys`, and `GET /api/tenant/keys` read, and `DELETE /api/keys/{key_id}` ends one.
  The reads derive `expiring-soon`.
- Creating and ending each write an act. With sign-in off, all five answer `409 sign-in-disabled`. All are under the
  flag.

## Acceptance

- A key created with no date expires 90 days later, or at the tenant's limit when that is lower. One asked to outlive
  the limit is refused with the longest allowed (`blizzard:component-test-scoped`).
- A contributor is refused a key for an identity holding `admin`, and `choices` does not offer it
  (`blizzard:component-test-scoped`).
- A key holding `admin` makes a member a contributor, and is refused `people-only` when it creates a key. One holding
  `contributor` is refused the member change (`blizzard:component-test-scoped`).
- A member granted `winter` alone, with no tenant-wide role, creates, lists, and revokes a key of their own
  (`blizzard:component-test-scoped`).
- No answer but the 201 holds the value (`blizzard:component-test-scoped`).
- A replacement takes the name while the old key still works; without `replaces` the name is refused
  (`blizzard:component-test-scoped`).
- An admin lists everyone's keys with their last use and ends one; its next call is refused, and another key and a
  session go on working. A contributor gets 404 for another's key and 403 for the tenant's list
  (`blizzard:component-test-scoped`).
- A key 14 days from expiry shows as expiring soon, and one 15 days away does not (`blizzard:unit-test-scoped`).
- The documents match, and the change note names the flag (`blizzard:openapi-drift`, `web:client-drift`,
  `fleet-cli:slice`, `blizzard:change-notes`).
