---
name: board-approve-code
external: github:c5xlabs/winter-fleet#3163
depends-on:
  - device-approval
  - board-own-keys
code:
  - blizzard/web/projects/hub/src/app/shell/app.routes.ts::routes
---

# Approve a code on the board

Adds the `/activate` page a person opens on any device ([Approving by code](../spec.md#approving-by-code)). Delivers the
page of `product:approve-by-code` and `engineering:machine-name-unverified`.

## Change

- The page takes a code, shows which machine asks, from where, and when, and grants a sign-in or a key set up there, in
  a tenant the person picks.
- It labels the name and the address as what the machine says, warns the person to approve only a code they asked for,
  and selects neither grant.
- With the flag off the route is absent.
- A person who is not signed in signs in and comes back to the page.

## Acceptance

- At the narrow viewport, a person enters a code and approves it as a key, and the request redeems as that key
  (`blizzard:ui-scoped`).
- Neither grant is selected at first, and approving is disabled until one is (`web:unit-test-scoped`).
- The machine's name and address carry their label, and the warning shows (`web:unit-test-scoped`).
- A dead code, a spent request, and the hub's refusals each show their own message (`web:unit-test-scoped`).
- Opened without a session, the page returns after sign-in (`blizzard:ui-scoped`).
