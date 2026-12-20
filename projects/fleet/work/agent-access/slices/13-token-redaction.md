---
name: token-redaction
code:
  - blizzard/src/blizzard/runner/harness/harness_shared.py::cap_block
  - blizzard/src/blizzard/runner/harness/transcript.py::NormalizedTurn
  - blizzard/src/blizzard/runner/leases/asks.py::AskService
  - blizzard/src/blizzard/runner/lifecycle/attempt.py::Attempt
  - blizzard/src/blizzard/foundation/logging.py::configure
---

# Remove tokens from what a runner stores

Replaces Blizzard tokens in transcripts and in every other text a runner keeps, so a credential an agent prints cannot
be picked up later (`product:scoped-credential`). It protects the tokens that exist today too, so it is not behind the
flag (`decision:agent-access/one-flag`). Spec [Environment of a session](../spec.md#environment-of-a-session).

## Change

- The shared normalizer replaces `bzw_`, `bzk_`, `bza_`, and `bzr_` tokens for every harness binding, before the length
  cap, so the runner's page, what it ships, and what its judge reads are clean.
- Artifacts, questions, failure tails, and logs are cleaned before they are stored.
- Each binding's normalizer version moves, as any change to its output does. Transcripts already stored are left alone.

## Acceptance

- Each prefix is replaced wherever it stands in a text, including one the length cap would cut through, and a word that
  only resembles one is kept (`blizzard:unit-test-scoped`).
- For every harness binding, a token in a prompt, a tool's input, and a tool's output is absent from the normalized
  turns (`blizzard:unit-test-scoped`).
- A token in a submitted artifact, a question, a failed attempt's tail, and a log line is absent from the store and the
  log (`blizzard:component-test-scoped`).
