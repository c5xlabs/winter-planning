---
name: cli-install-key
external: github:c5xlabs/winter-fleet#3155
depends-on:
  - present-key
  - cli-manage-keys
code:
  - blizzard/projects/hub-cli/src/sessions.rs::Sessions
---

# Install a key on a machine

Stores a key for each hub and tenant in `keys.json`, through `winter hub key install`, `key uninstall`, and
`key create --install` ([CLI](../spec.md#cli)). Delivers `engineering:key-install-hidden-input` and the installing half
of `product:manage-keys`.

## Change

- `install` reads the value from a hidden prompt, or standard input when that is no terminal, and asks
  `GET /api/keys/self` about it before storing it.
- The file is the spec's, beside `sessions.json`, mode 0600 in a 0700 directory. Installing for the same hub and tenant
  swaps the value in one write.
- With a session stored, installing says that commands go on using the sign-in unless the key is named.
- No command uses an installed key yet.

## Acceptance

- A pasted value is stored with its name, tenant, and expiry, and one the hub refuses is not stored (`fleet-cli:slice`).
- A value given as an argument is a usage error, and no output repeats it (`fleet-cli:slice`).
- Keys of other hubs and tenants survive an install, a replacement, and an uninstall (`fleet-cli:slice`).
- The file's and directory's modes hold, and an interrupted write leaves the old file whole (`fleet-cli:bootstrap`).
- The notice prints with a session stored and not without one (`fleet-cli:slice`).
- The Python client's contract is unchanged, and the change note names the flag (`blizzard:cli-contract`,
  `blizzard:change-notes`).
