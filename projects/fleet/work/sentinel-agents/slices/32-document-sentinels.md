---
name: document-sentinels
external: github:c5xlabs/winter-fleet#3205
depends-on:
  - define-on-the-board
  - sentinel-commands
  - runner-sentinels-page
---

# Operator documentation

Documents sentinels for the people who define them and run them. Serves `product:manage-sentinels` and
`product:runner-volunteers`. Sources [definition.md](../spec/definition.md), [wakes.md](../spec/wakes.md), and
[runner.md](../spec/runner.md).

## Change

- Adds a page to `docs/deployment/` on defining a sentinel, what it can reach, its limits, notes, and reports, why one
  waits, and how to look at a cut-short event again. It says that the feature is behind its flag.
- The runner settings page gains `sentinels` and `sentinel_env`; the tracing page, the wake's trace; the spend page, the
  daily limit; the page on OpenCode, what web search needs.
- The page tells an operator to install the hub client on each host whose runners serve sentinels.
- The page says which harness versions were checked for the tool lockdown.

## Acceptance

- Every command, key, and link on these pages exists (`blizzard:docs-references`).
- The definition in the page parses, read by the test from the page itself (`blizzard:unit-test-scoped`).
