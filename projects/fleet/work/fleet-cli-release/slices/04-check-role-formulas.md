---
name: check-role-formulas
external: github:paul-gross/blizzard#2876
depends-on:
  - package-role-archives
---

# Check standalone formulas against the staged archives

Implement `formula` from [archive and formula](../spec.md#archive-and-formula) for `engineering:client-archives` and
`product:install-either-client`. The proof is local to CI while `decision:platform/homebrew-components` remains open.

## Change

- Generate a role formula from each checked pair and validate its URL and digest before rewriting to local files.
- Provide the older fixture, pinned setup and isolated install, upgrade, invocation and uninstall lifecycle. Leave the
  shared tap and the operator's version cache alone.

## Acceptance

- `blizzard:unit-test-scoped`: the command refuses a non-CI environment before touching Homebrew. Wrong target, URL or
  digest, a failed lifecycle step or lost cache marker fails the proof with a named reason.
- `blizzard:unit-test-scoped`: a recording Homebrew fixture observes the two independent formula lifecycles and only
  staged archive URLs. Neither formula enters the release directory.
