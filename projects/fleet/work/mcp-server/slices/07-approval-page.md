---
name: approval-page
depends-on:
  - approval-decision
code:
  - blizzard/web/projects/hub/src/app/shell/app.routes.ts::routes
  - blizzard/src/winter_fleet/foundation/web.py::Frontend
---

# The approval page

Adds the board's `/connect/{request_id}` page ([Approving](../spec.md#approving)), where a person sees who is asking and
chooses who it will be. Delivers the page of `product:choose-identity` and the approval of
`product:connect-by-approval`, ordered by `decision:mcp-server/connection-identity`.

## Change

- The page names the app and the site its access is sent to, marks a registered app's name as unverified, and says when
  the site is the person's own machine.
- It asks for the tenant only when there are several, then lists identities, a new identity, and last the person
  themselves, with nothing selected.
- The role and area show beside the choice, and only then can the person approve. Approving or declining sends the
  browser back to the app.
- The page cannot be framed, and is absent while the flag is off.

## Acceptance

- The order, the empty selection, and the disabled button until a choice shows its role and area are pinned
  (`web:unit-test-scoped`).
- A person creates `grok-bot` as `guest` in `winter`, approves, and reaches the app's address with a code; another
  declines and reaches it with the refusal (`blizzard:ui-scoped`).
- An expired, decided, or unknown request says so and offers nothing to approve (`web:unit-test-scoped`).
- The response that serves the page carries `frame-ancestors 'none'` (`blizzard:component-test-scoped`).
- The page reads well at phone and desktop widths (`web:manual-board`).
