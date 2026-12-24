---
name: connections-board
depends-on:
  - connection-oversight
code:
  - blizzard/web/projects/hub/src/app/settings/settings.routes.ts::SETTINGS_ROUTES
  - blizzard/web/projects/hub/src/app/settings/account/account-page.ts::AccountPage
  - blizzard/web/projects/hub/src/app/settings/members/members-page.ts::MembersPage
---

# Connections on the board

Shows connections beside keys, in a person's account settings and in the tenant's ([Oversight](../spec.md#oversight)).
Delivers the board's part of `product:standing-connection`.

## Change

- A person's page lists their connections, with what each acts as and when it was last used, and ends one.
- The tenant's page lists everyone's to those who hold `user:manage`.
- On a hub with sign-in off, the page says that connections need sign-in. With the flag off it is absent.

## Acceptance

- Each state of the page, and who sees the tenant's list, is pinned (`web:unit-test-scoped`).
- A person ends a connection and it shows as ended (`blizzard:ui-scoped`).
- The pages read well at phone and desktop widths (`web:manual-board`).
