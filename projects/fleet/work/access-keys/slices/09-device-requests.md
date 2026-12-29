---
name: device-requests
external: github:c5xlabs/winter-fleet#3142
depends-on:
  - tenant-key-lifetime
code:
  - blizzard/src/winter_fleet/hub/store/schema.py::GLOBAL_TABLES
  - blizzard/src/winter_fleet/hub/auth/throttle.py::IpThrottle
  - blizzard/src/winter_fleet/foundation/origin.py::Origin
---

# A machine's request for a code

Adds the machine's half of [Approving by code](../spec.md#approving-by-code): asking for a code and polling for its
answer. Delivers `engineering:standard-device-grant`'s request, interval, and errors.

## Change

- One revision adds `device_requests` to `GLOBAL_TABLES`. Rows a day past expiry go when a new one is written.
- `POST /api/auth/device/code` and `POST /api/auth/device/token` answer as RFC 8628 says, with the limits of
  [System](../spec.md#system). Both codes are stored as hashes.
- No one can approve a request yet, so a poll answers pending until the code expires. Both routes are under the flag and
  answer `409 sign-in-disabled` with sign-in off.

## Acceptance

- A poll answers `authorization_pending`, then `expired_token` after 600 s. One sooner than the interval answers
  `slow_down` and adds 5 s (`blizzard:component-test-scoped`).
- An unknown device code, a wrong client, a wrong grant type, and a machine name that is empty, too long, or unprintable
  each answer the spec's error, with `Cache-Control: no-store` (`blizzard:component-test-scoped`).
- The eleventh request in a moment from one address answers 429 (`blizzard:component-test-scoped`).
- `verification_uri` follows `public_url`, or the request's base URL when that is unset, and no answer carries a link
  with the code filled in (`blizzard:component-test-scoped`).
- The revision walks up and down (`blizzard:component-test-scoped`). The store and OpenAPI documents match, and the
  change note names the flag (`blizzard:store-contract`, `blizzard:openapi-drift`, `web:client-drift`,
  `fleet-cli:slice`, `blizzard:change-notes`).
