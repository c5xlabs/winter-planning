---
name: fleet-session-cli
code:
  - blizzard/src/blizzard/hub/cli/context.py::CliContext
  - blizzard/projects/hub-cli/src/sessions.rs::Sessions
  - blizzard/projects/hub-cli/src/access.rs::run
---

# Use only the credential a fleet session was given

Makes both hub CLIs take their credential from the session a runner launched, and from nowhere else there. Delivers
`engineering:fleet-session-credential` for `product:work-identity`. It acts only where `BLIZZARD_FLEET` is set, so it
needs no flag (`decision:agent-access/one-flag`). Spec [Environment of a session](../spec.md#environment-of-a-session).

## Change

- With `BLIZZARD_FLEET` and `BLIZZARD_HUB_TOKEN`, a command sends that token to `BZ_HUB_URL` in `BZ_HUB_TENANT`, and
  exits 2 when `--hub-url` or `--tenant` names anything else.
- With `BLIZZARD_FLEET` alone, a command opens no credential file and sends no credential. On a 401 it exits 1 with
  `this step has no access to the hub`.
- `login` and `logout` exit 1 in either case.
- With `BLIZZARD_FLEET` unset, nothing changes.

## Acceptance

- On a machine with a stored sign-in, a fleet session without a token sends no credential and never opens the store;
  with one it sends the token alone, in both CLIs (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- A builder's requeue against a hub with sign-in on exits 1 with the message, and the same command against a hub with
  sign-in off answers as today (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- A conflicting option exits 2, and the two CLIs answer alike (`fleet-cli:slice`).
- The commands' contract file is unchanged (`blizzard:cli-contract`).

## Out of scope

- `--as-key` and the key commands: `key-boundary`.
