---
name: token-redaction
external: github:c5xlabs/winter-fleet#3188
depends-on:
  - epic:access-keys
code:
  - blizzard/src/winter_fleet/runner/harness/harness_shared.py::cap_block
  - blizzard/src/winter_fleet/runner/harness/transcript.py::NormalizedTurn
  - blizzard/src/winter_fleet/runner/leases/asks.py::AskService
  - blizzard/src/winter_fleet/runner/lifecycle/attempt.py::Attempt
---

# Remove tokens from what a runner stores

Replaces Winter Fleet's tokens in transcripts and in every other text a runner keeps, so a credential an agent prints
cannot be picked up later (`product:scoped-credential`). It protects an access key too, so it is not behind the flag
(`decision:agent-access/one-flag`). Spec [Environment of a session](../spec.md#environment-of-a-session).

## Change

- `wfw_` joins the pattern `epic:access-keys` keeps in `foundation/`, which cleans spans and logs.
- Each harness binding's normalizer replaces what the pattern matches before the length cap, so the runner's page, what
  it ships, and what its judge reads are clean.
- Artifacts, questions, and failure tails are cleaned before they are stored.
- Each binding's normalizer version moves, as any change to its output does. Transcripts already stored are left alone.

## Acceptance

- A step token and an access key are each replaced wherever they stand in a text, including one the length cap would cut
  through, and a word that only resembles one is kept (`blizzard:unit-test-scoped`).
- For every harness binding, a token in a prompt, a tool's input, and a tool's output is absent from the normalized
  turns (`blizzard:unit-test-scoped`).
- A token in a submitted artifact, a question, a failed attempt's tail, and a log line is absent from the store and the
  log (`blizzard:component-test-scoped`).
