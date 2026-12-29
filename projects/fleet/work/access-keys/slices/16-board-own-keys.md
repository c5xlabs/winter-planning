---
name: board-own-keys
external: github:c5xlabs/winter-fleet#3156
depends-on:
  - key-routes
code:
  - blizzard/web/projects/hub/src/app/settings/account/account-page.ts::AccountPage
---

# A person's keys on the board

Adds a person's keys to their account settings. Delivers the board's part of `product:manage-keys`,
`product:named-keys`, and `product:key-expiry` over [Managing keys](../spec.md#managing-keys).

## Change

- The account page lists the person's keys in the tenant, and creates, replaces, and revokes one.
- The form offers what `GET /api/keys/choices` answers: the role and area, or an identity, and an expiry up to the
  longest allowed. The value shows once, for copying.
- With sign-in off, the hub's message stands in place of the list. With the flag off, the section is absent.
- The form and the list are parts that the tenant's list and the approval page reuse.

## Acceptance

- A person creates a key with a name, what it acts as, and an expiry, sees its value once, and revokes it. A reload does
  not show the value again (`blizzard:ui-scoped`).
- A key ten days from expiry shows as expiring soon, and an ended one as ended (`web:unit-test-scoped`).
- The form offers no identity or role the hub did not (`web:unit-test-scoped`).
- The sign-in-off message and the flag-off state render (`web:unit-test-scoped`).
- The new parts' stories render (`web:story-render`).
