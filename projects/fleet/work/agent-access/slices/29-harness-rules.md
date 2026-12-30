---
name: harness-rules
external: github:c5xlabs/winter-fleet#3171
depends-on:
  - agent-proof
  - held-bulk-changes
---

# State the new rules in blizzard-context

Brings Winter Fleet's domain model and architecture rules up to what the epic built, so later changes are planned and
reviewed against it. Covers `product:work-identity`, `engineering:runner-token-unchanged`,
`engineering:checked-at-the-hub`, and `engineering:hub-steps-apart` in `blizzard-context`. Spec
[Domain](../spec.md#domain).

## Change

- The domain model states the agent-operator, what a chunk and a cadence run as, the step's grant, and its end:
  `domain/graphs/nodes.md`, `domain/graphs/declared-sessions.md`, `domain/work/chunk.md`, `domain/cadences.md`,
  `domain/execution/acquisition.md`, and `domain/humans/takeover.md`.
- The architecture's worker boundary states which processes get a hub credential and that it is applied after the
  overlay, and its fleet wire the `features` a runner declares.
- A rule requires a new way to change promoted work, a cadence, or a graph to take the `covers` condition, and a new
  kind of act to be given its actor kind.
- The new rules are written as that repository's rule files are, each with how to detect a breach.

## Acceptance

- Formatting and lint pass (`blizzard-context:markdown-format`, `blizzard-context:markdown-lint`,
  `blizzard-context:markdown-prose-lint`).
- Every citation and link resolves, and every new file is reached from its hub (`blizzard-context:reference-lint`).
- No statement repeats one the code's own documents own (`blizzard:restatement-sweep`).
