---
name: tenant-key-lifetime
depends-on:
  - epic:access-model
code:
  - blizzard/src/blizzard/hub/domain/urgency/settings.py::TenantSettings
  - blizzard/src/blizzard/hub/api/settings.py::patch_settings
  - blizzard/src/blizzard/wire/urgency.py::SettingsPatchRequest
  - blizzard/src/blizzard/wire/config.py::SettingsEntry
  - blizzard/src/blizzard/hub/cli/settings.py::settings_unset
  - blizzard/projects/hub-cli/src/settings.rs::run
---

# A tenant's limit on key lifetime

Adds the tenant setting `max_key_lifetime_days` on every surface that edits a tenant setting ([Data](../spec.md#data)),
and declares the epic's flag (`decision:access-keys/flag`). Delivers the tenant half of `product:key-expiry`.

## Change

- The flag `access-keys`, scope `hub`, is declared off in `foundation/flags/registry.toml`.
- `tenant_settings` gains the nullable column, by a revision of its own. `GET` and `PATCH /api/settings`, the `settings`
  section of a configuration file, and the export carry the setting, under `config:edit` and the flag. A change writes a
  change row.
- `hub settings get`, `set`, and `unset` take the key in both CLIs. It is the first tenant setting that can be unset;
  `default_urgency` still cannot be.
- No key is read or changed.

## Acceptance

- 1 and 365 are stored, 0 and 366 are refused, and `null` clears the setting. A caller without `config:edit` is refused
  (`blizzard:component-test-scoped`).
- A file stating the setting applies it, and its export gives it back. A file without it changes nothing
  (`blizzard:component-test-scoped`).
- With the flag off, the field is accepted and ignored, and answers its default (`blizzard:component-test-scoped`,
  `blizzard:flag-lifecycle`).
- Both clients set, print, and unset the key alike (`fleet-cli:slice`).
- The documents match and break no supported release (`blizzard:openapi-drift`, `blizzard:contract-drift`,
  `blizzard:cli-contract`, `web:client-drift`, `blizzard:compat`).
