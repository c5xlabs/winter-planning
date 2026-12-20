---
name: role-labels
depends-on:
  - epic:winter-rebrand/client-adoption
code:
  - blizzard/web/projects/fleet/src/lib/shell/board-header/board-header.ts::BoardHeader
  - blizzard/web/projects/fleet/src/lib/shell/mobile-chrome/mobile-appbar.ts::MobileAppbar
---

# Identify the product and role on both web surfaces

Apply the [surface map](../spec.md#system) and [copy boundary](../spec.md#domain) for `product:fleet-identity` and
`engineering:display-boundary` under `engineering:identity-boundary`.

## Change

- Update both app documents, marks, loading content, sign-in, navigation, panels and error states. Give compact controls
  the same accessible product and role names.
- Include the fixture with Blizzard in both owned labels and user data, including the hub address
  `https://blizzard.example.invalid`. Keep routes, selectors and machine keys.
- Extend `blizzard:wheel-smoke` with an external browser fixture against both installed apps outside the checkout.
  Inspect the initial document with scripting disabled and the loaded apps with scripting enabled.

## Acceptance

- `web:unit-test-scoped` checks role labels, user values and disconnected states.
- `blizzard:wheel-smoke` checks each packaged title and accessible name before and after boot. Missing bundles fail.
- `blizzard:ui-scoped` checks deep links, transcript text and original artifact bytes.
