---
name: agent-guidance
depends-on:
  - connect-and-work-proof
---

# What agents need to know of connections

States the new concept and the new rules where agents look for them: the domain model and architecture in
`blizzard-context`, and the interactive roles in `blizzard-usage`. Records `decision:mcp-server/served-by-the-hub`,
`decision:mcp-server/public-listener`, and `engineering:connection-one-check` as standing rules.

## Change

- The domain model gains the connection: who may approve one, whom it acts as, that it reaches what both allow, how it
  ends, and that it belongs to one tenant.
- The architecture gains two rules: a route is served on the second listener only when marked public, and a tool runs
  the board's own function for its act behind the one check.
- `blizzard-usage` tells an agent session how a connected assistant differs from a person using the CLI and from a
  worker, and how to list and end connections.

## Acceptance

- In `blizzard-context`, the statements pass `blizzard-context:markdown-format`, `blizzard-context:markdown-lint`,
  `blizzard-context:markdown-prose-lint`, and `blizzard-context:reference-lint`.
- In `blizzard-usage`, `dprint check` and `rumdl check .` pass, and each command shown is in the exported CLI contract.
