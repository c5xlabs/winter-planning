---
name: tenant-key-lifetime
external: github:c5xlabs/winter-fleet#3136
depends-on:
  - key-record
code:
  - blizzard/src/winter_fleet/hub/domain/urgency/settings.py::TenantSettings
  - blizzard/src/winter_fleet/hub/api/settings.py::patch_settings
  - blizzard/src/winter_fleet/wire/urgency.py::SettingsPatchRequest
  - blizzard/src/winter_fleet/wire/config.py::SettingsEntry
  - blizzard/projects/hub-cli/src/settings.rs::run
---

# A tenant's limit on key lifetime

Adds the tenant setting `max_key_lifetime_days` on every surface that edits a tenant setting ([Data](../spec.md#data)),
and declares the epic's flag (`decision:access-keys/flag`). Delivers the tenant half of `product:key-expiry`. Its
command-line part is `winter hub`'s alone (`decision:new-client-commands`).

## Change

- The flag `access-keys`, scope `hub`, is declared off in `foundation/flags/registry.toml`.
- `tenant_settings` gains the nullable column, by a revision of its own. `GET` and `PATCH /api/settings`, the `settings`
  section of a configuration file, and the export carry the setting, under `config:edit` and the flag. A change writes a
  change row.
- `winter hub settings get`, `set`, and `unset` take the key, and the parity suite lists it as the native client's own.
  It is the first tenant setting that can be unset; `default_urgency` still cannot be.
- No key is read or changed.

## Acceptance

- 1 and 365 are stored, 0 and 366 are refused, and `null` clears the setting. A caller without `config:edit` is refused
  (`blizzard:component-test-scoped`).
- A file stating the setting applies it, and its export gives it back. A file without it changes nothing
  (`blizzard:component-test-scoped`).
- With the flag off, the field is accepted and ignored, and answers its default (`blizzard:component-test-scoped`,
  `blizzard:flag-lifecycle`).
- `winter hub` sets, prints, and unsets the key, and still refuses to unset `default_urgency` (`fleet-cli:slice`).
- The revision walks up and down (`blizzard:component-test-scoped`).
- The documents match and break no supported release, the Python client's contract is unchanged, and the change note
  names the flag (`blizzard:store-contract`, `blizzard:openapi-drift`, `blizzard:contract-drift`,
  `blizzard:cli-contract`, `web:client-drift`, `blizzard:compat`, `blizzard:change-notes`).
