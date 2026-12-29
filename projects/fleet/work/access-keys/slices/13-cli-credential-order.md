---
name: cli-credential-order
external: github:c5xlabs/winter-fleet#3155
depends-on:
  - cli-install-key
code:
  - blizzard/projects/fleet-cli-core/src/setting_names.rs::SettingName
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/src/main.rs::refuse
---

# Which credential a command uses

Picks the credential of every `winter hub` command by steps 2 to 5 of
[Which credential a command uses](../spec.md#which-credential-a-command-uses), and adds `whoami`. Delivers
`engineering:session-before-key` and the rest of `product:manage-keys`.

## Change

- One selection takes the named key, the session, or the installed key. A named key is used or the command fails.
- `--as-key` is on every hub command, and `WH_KEY` does the same. It is the first setting with no old name.
- A session that has lapsed falls back to the installed key once, and says so on standard error.
- A refused key's message names the key, and the date it expired or was revoked. `whoami` prints who the next command
  acts as, why, and in which tenant.
- A rule that comes before step 2 stays before it, and none is added here.

## Acceptance

- With a session and a key both stored, a command sends the session, and with `--as-key` or `WH_KEY` it sends the key. A
  refused change by a named `guest` key fails and never retries as the person (`fleet-cli:slice`).
- A named key that is not installed, and one installed in several tenants with none named, exit 2 and list the choices
  before any request (`fleet-cli:slice`).
- With a key in each of two tenants, each command uses the key of the tenant it names, and one that names neither exits
  2 (`fleet-cli:slice`).
- A lapsed session falls back once, and a second 401 ends the command (`fleet-cli:slice`).
- After `winter hub logout` the key is used (`fleet-cli:slice`).
- A command refused for an expired, a revoked, or an unknown key prints the spec's line for each (`fleet-cli:slice`).
- A key's value given to `--as-key` or `WH_KEY` exits 2, and no output repeats it (`fleet-cli:slice`).
- With neither flag nor key, every existing command sends what it sends today (`fleet-cli:slice`).
- The Python client's contract is unchanged, and the change note names the flag (`blizzard:cli-contract`,
  `blizzard:change-notes`).

## Out of scope

- Step 1, the credential inside a session the fleet runs, is `epic:agent-access`'s.
