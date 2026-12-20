---
name: key-usage-guidance
depends-on:
  - turn-on-keys
---

# Guide agents that hold a key

Tells an agent outside the fleet how to use the key it was given, in `blizzard-usage`. Serves `product:manage-keys`: an
assistant on a signed-in person's machine has to name its key.

## Change

- `context/connection.md` covers checking `whoami`, naming a key, asking a person for a code or a key, and what an
  expired or refused key means. It keeps the rule that a refusal never justifies another identity.
- The workspace binding's facts gain which key, if any, a session uses.

## Acceptance

- Each command it shows is in the exported CLI contract, checked by reading it against `contracts/cli/hub.json`
  (`blizzard:cli-contract` keeps that document true).
- The Markdown passes the repository's declared checks, `dprint check` and `rumdl check .`.
