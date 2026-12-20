---
name: cli-credential-order
depends-on:
  - cli-install-key
code:
  - blizzard/src/blizzard/hub/cli/context.py::CliContext
  - blizzard/src/blizzard/hub/cli/wiring.py::ConnectionOptions
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/src/main.rs::refuse
---

# Which credential a command uses

Picks the credential of every hub command in both CLIs by steps 2 to 5 of
[Which credential a command uses](../spec.md#which-credential-a-command-uses), and adds `hub whoami`. Delivers
`engineering:session-before-key` and the rest of `product:manage-keys`.

## Change

- One selection in each CLI takes the named key, the session, or the installed key. A named key is used or the command
  fails.
- `--as-key` is on every hub command, and `BZ_HUB_KEY` does the same.
- A session that has lapsed falls back to the installed key once, and says so on standard error.
- An expired key's refusal names the key and the date. `whoami` prints who the next command acts as, why, and in which
  tenant.
- A rule that comes before step 2 stays before it, and none is added here.

## Acceptance

- With a session and a key both stored, a command sends the session, and with `--as-key` or `BZ_HUB_KEY` it sends the
  key. A refused change by a named `guest` key fails and never retries as the person (`fleet-cli:slice`).
- A named key that is not installed, and one installed in several tenants with none named, exit 2 and list the choices
  before any request (`fleet-cli:slice`).
- With a key in each of two tenants, each command uses the key of the tenant it names, and one that names neither exits
  2 (`fleet-cli:slice`).
- A lapsed session falls back once, and a second 401 ends the command (`fleet-cli:slice`).
- After `hub logout` the key is used (`fleet-cli:slice`).
- A command refused for an expired key prints the spec's line (`fleet-cli:slice`).
- With neither flag nor key, every existing command sends what it sends today (`fleet-cli:slice`,
  `blizzard:cli-contract`, `blizzard:compat`).

## Out of scope

- Step 1, the credential inside a session the fleet runs, is `epic:agent-access`'s.
