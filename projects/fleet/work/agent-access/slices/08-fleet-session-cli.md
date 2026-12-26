---
name: fleet-session-cli
external: github:c5xlabs/winter-fleet#3082
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/src/main.rs::refuse
  - blizzard/projects/hub-cli/src/sessions.rs::Sessions
  - blizzard/projects/hub-cli/src/access.rs::run
  - blizzard/src/winter_fleet/foundation/operator_sessions/internal/session_file.py::SessionFile
---

# Use only the credential a fleet session was given

Makes `winter hub` take its credential from the session a runner launched, and from nowhere else there, and keeps every
other program from the machine's sign-in. Delivers `engineering:fleet-session-credential` for `product:work-identity`.
It acts only where `WR_FLEET` is set, so it needs no flag (`decision:agent-access/one-flag`). Spec
[Environment of a session](../spec.md#environment-of-a-session).

## Change

- With `WR_FLEET` and `WH_TOKEN`, a `winter hub` command sends that token to `WH_URL` in `WH_TENANT`, and exits 2 when
  `--hub-url` or `--tenant` names anything else.
- With `WR_FLEET` alone, a command opens no credential file and sends no credential. On a 401 it exits 1 with
  `this step has no access to the hub`.
- `login` and `logout` exit 1 in either case.
- With `WR_FLEET` set, `SessionFile` answers no sign-in and refuses to store one, so `winter-fleet runner init` and
  `blizzard hub` use none either. Neither reads `WH_TOKEN`.
- With `WR_FLEET` unset, nothing changes.

## Acceptance

- On a machine with a stored sign-in, a fleet session without a token sends no credential and never opens the store;
  with one it sends the token alone (`fleet-cli:slice`).
- A builder's requeue against a hub with sign-in on exits 1 with the message, and the same command against a hub with
  sign-in off answers as today (`fleet-cli:slice`).
- A conflicting option exits 2 (`fleet-cli:slice`).
- On the same machine, `winter-fleet runner init` and a `blizzard hub` command in a fleet session send no credential
  (`blizzard:component-test-scoped`).
- The Python commands' contract file is unchanged (`blizzard:cli-contract`).

## Out of scope

- `--as-key` and the key commands: `key-boundary`.
