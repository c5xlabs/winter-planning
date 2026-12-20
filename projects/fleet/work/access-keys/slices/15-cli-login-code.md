---
name: cli-login-code
depends-on:
  - device-approval
  - cli-credential-order
code:
  - blizzard/src/blizzard/hub/cli/auth.py::login
  - blizzard/src/blizzard/hub/cli/login.py::Login
  - blizzard/projects/hub-cli/src/access.rs::run
---

# Sign in or get a key with a code

Adds `hub login --code` to both CLIs, the machine's side of [the flow](../spec.md#a-code-from-request-to-credential).
Delivers the CLI's part of `product:approve-by-code`.

## Change

- The command prints the code and the address, polls at the interval the hub gives, and stores the session or installs
  the key it receives.
- `--machine-name` defaults to the host's name. The browser and paste flows stay as they are.

## Acceptance

- A session is stored and a key installed, according to `kind`, and neither value is printed (`fleet-cli:slice`).
- `slow_down` lengthens the wait (`fleet-cli:bootstrap`, `blizzard:unit-test-scoped`).
- A denied, an expired, and a used code each exit 1 saying which, and a refusal at the last poll prints the hub's words.
  Nothing is stored (`fleet-cli:slice`).
- The command surface matches its document (`blizzard:cli-contract`, `blizzard:contract-drift`).
