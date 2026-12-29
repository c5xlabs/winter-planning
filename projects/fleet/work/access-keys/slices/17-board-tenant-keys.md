---
name: board-tenant-keys
external: github:c5xlabs/winter-fleet#3156
depends-on:
  - board-own-keys
code:
  - blizzard/web/projects/hub/src/app/settings/members/members-page.ts::MembersPage
  - blizzard/web/projects/hub/src/app/settings/settings-tabs.ts::SettingsTabs
---

# A tenant's keys on the board

Shows a tenant's admins every key that reaches their tenant, beside its members and roles. Delivers the board's part of
`product:key-oversight`.

## Change

- The tenant's settings gain a keys page for a holder of a tenant-wide `user:manage`: each key's name, person, what it
  acts as, expiry, and last use, with a control to revoke it.
- Nobody else sees the page or its tab, and with the flag off nobody does.

## Acceptance

- An admin sees another member's key with its last use and revokes it (`blizzard:ui-scoped`).
- A contributor, and an admin of one project only, have no tab, and the page's own address shows them nothing
  (`web:unit-test-scoped`).
