---
name: runner-page-session
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/auth/session.py::SESSION_TTL
  - blizzard/src/blizzard/runner/api/federation.py::callback
external: github:paul-gross/blizzard#2775
---

# Runner page session length

Makes how long a sign-in to the runner's page lasts a host setting ([inventory.md](../spec/inventory.md) §Host).
Delivers part of `product:constants-promoted` and `engineering:one-read-path`.

## Change

- `auth.session_seconds`, a `pass` `INTEGER`, default `28800`, the first live key in the host's `auth` table. Each key
  is declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by `HostSettingsReader._resolve`'s
  copy-forward so a record write reaches it, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- The federation callback reads it for the session's expiry and the cookie's `max_age` in place of `SESSION_TTL`.

## Acceptance

- A session's expiry and cookie `max_age` follow the configured value: `blizzard:unit-test-scoped`.
- No code reference to `SESSION_TTL` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
