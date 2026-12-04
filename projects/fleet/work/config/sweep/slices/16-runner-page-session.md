---
name: runner-page-session
code:
  - blizzard/src/blizzard/runner/auth/session.py::SESSION_TTL
  - blizzard/src/blizzard/runner/api/federation.py
---

# Runner page session length

Makes how long a sign-in to the runner's page lasts a host setting ([inventory.md](../spec/inventory.md) §Host).
Delivers part of `product:constants-promoted` and `engineering:one-read-path`.

## Change

- `auth.session_seconds`, a `pass` `INTEGER`, default `28800`, the first live key in the host's `auth` table. Each key
  is declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by `HostSettingsReader._resolve`'s
  copy-forward so a record write reaches it, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- The federation callback reads it for the session's expiry and the cookie's `max_age` in place of `SESSION_TTL`.

## Acceptance

- A session's expiry and cookie `max_age` follow the configured value: `blizzard:unit-test-scoped`.
- The key is in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
