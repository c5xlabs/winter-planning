---
name: cli-login-code
external: github:c5xlabs/winter-fleet#3163
depends-on:
  - device-approval
  - cli-credential-order
code:
  - blizzard/projects/hub-cli/src/access.rs::run
---

# Sign in or get a key with a code

Adds `winter hub login --code`, the machine's side of [the flow](../spec.md#a-code-from-request-to-credential). Delivers
the CLI's part of `product:approve-by-code`.

## Change

- The command prints the code and the address, polls at the interval the hub gives, and stores the session or installs
  the key it receives.
- `--machine-name` defaults to the host's name. The browser and paste flows stay as they are.

## Acceptance

- A session is stored and a key installed, according to `kind`, and neither value is printed (`fleet-cli:slice`).
- `slow_down` lengthens the wait (`fleet-cli:bootstrap`).
- A denied, an expired, and a used code each exit 1 saying which, and a refusal at the last poll prints the hub's words.
  Nothing is stored (`fleet-cli:slice`).
- The Python client's contract is unchanged, and the change note names the flag (`blizzard:cli-contract`,
  `blizzard:change-notes`).
