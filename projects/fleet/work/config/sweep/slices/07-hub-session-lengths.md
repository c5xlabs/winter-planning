---
name: hub-session-lengths
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/auth/service.py::AuthService
  - blizzard/src/blizzard/hub/auth/wiring.py::auth_service
  - blizzard/src/blizzard/hub/api/auth_login.py::callback
external: github:paul-gross/blizzard#2763
---

# Hub session lengths

Makes how long a hub sign-in lasts settings ([inventory.md](../spec/inventory.md) §Hub). Delivers part of
`product:constants-promoted` and `engineering:one-read-path`.

## Change

- `auth.session_idle_seconds` (default `86400`) and `auth.session_max_age_seconds` (default `2592000`), `pass` `INTEGER`
  keys. Each key is declared in `hub/config_keys.py`, parsed in `hub/config.py`, exported to
  `contracts/config/hub.json`, and given a web settings catalog entry, its account in `docs/deployment/hub-settings.md`,
  a row in the knob list, and a change note (`engineering:knob-account`).
- `AuthService` takes both as callables from `HubConfigSource` in place of `IDLE_TTL` and `ABSOLUTE_MAX_AGE`; the
  sign-in cookie's `max_age` in `hub/api/auth_login.py` reads the max-age key instead of importing the constant.
- `TOUCH_GRANULARITY`, `STATE_TTL`, and `CLI_CODE_TTL` stay in code.

## Acceptance

- A session idle past the configured idle value, or older than the configured max age, is refused:
  `blizzard:unit-test-scoped`.
- The cookie's `max_age` equals the configured max age: `blizzard:component-test-scoped`.
- No code reference to `IDLE_TTL`, `ABSOLUTE_MAX_AGE` remains, and comments and tests naming it are updated:
  `blizzard:typecheck`.
- The keys are in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers exactly the hub's live keys: `web:unit-test-scoped` on `hub-settings-catalog.model.spec.ts`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
