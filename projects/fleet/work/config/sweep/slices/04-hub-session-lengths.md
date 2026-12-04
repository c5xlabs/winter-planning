---
name: hub-session-lengths
code:
  - blizzard/src/blizzard/hub/auth/service.py::AuthService
  - blizzard/src/blizzard/hub/auth/wiring.py::auth_service
  - blizzard/src/blizzard/hub/api/auth_login.py
---

# Hub session lengths

Makes how long a hub sign-in lasts settings ([inventory.md](../spec/inventory.md) §Hub). Delivers part of
`product:constants-promoted` and `engineering:one-read-path`.

## Change

- `auth.session_idle_seconds` (default `86400`) and `auth.session_max_age_seconds` (default `2592000`), `pass` `INTEGER`
  keys. Each key is declared in `hub/config_keys.py`, parsed in `hub/config.py`, exported to
  `contracts/config/hub.json`, given a web settings catalog entry, and given its account in
  `docs/deployment/hub-settings.md` (`engineering:knob-account`), with a change note.
- `AuthService` takes both as callables from `HubConfigSource` in place of `IDLE_TTL` and `ABSOLUTE_MAX_AGE`; the
  sign-in cookie's `max_age` reads the max-age key instead of importing the constant.
- `TOUCH_GRANULARITY`, `STATE_TTL`, and `CLI_CODE_TTL` stay in code.

## Acceptance

- A session idle past the configured idle value, or older than the configured max age, is refused:
  `blizzard:unit-test-scoped`.
- The cookie's `max_age` equals the configured max age: `blizzard:component-test-scoped`.
- The keys are in the hub contract and the catalog: `blizzard:config-contract`, `web:unit-test-scoped`.
