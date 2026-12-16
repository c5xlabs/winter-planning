---
name: update-command
external: github:c5xlabs/winter#100
depends-on:
  - use-command
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/cli/src/main.rs::run
---

# Check and upgrade configured defaults independently

Implement the `Upgrade` flow in [Default changes](../spec.md#default-changes) for `product:component-update` and
`engineering:role-updates`. Under `decision:component-version-management/update-scope`, compare against the original
user default even when a different version runs here.

## Change

- Register named and all-role `update` with optional `--check`, help and a note. Collect all requested initial views
  before discovery. Skip unset roles, with the named and all-empty replies in the spec.
- Keep check mode metadata-only. Apply mode rechecks an unchanged baseline before reporting up-to-date and uses the
  guarded default commit only for a strictly newer stable candidate.
- Use [Replies and exits](../spec.md#replies-and-exits) for both versions, override sources and per-role failures.
  Release guards between roles and retain prior installations.

## Acceptance

- Both scopes and check forms parse; unknown roles and extra arguments fail before setup. Stable beats its RC, a
  higher-core prerelease default never downgrades, and an absent catalog row does not reset the baseline:
  `winter:unit-test`.
- An unset role triggers no discovery. Check mode reports both versions even if equal or older and never acquires or
  edits. A changed baseline also fails the up-to-date path. A later role cannot silently adopt a new baseline:
  `winter:component-test`.
- A newer stable release is verified before switching. The prior entry remains usable. Output names old and new defaults
  and the file and version still winning locally. Named update leaves every other role alone: `winter:service-test`.
- With valid or malformed repository overrides, check and apply both ignore a newer fork-only release. Only the official
  candidate's assets are fetched on apply: `winter:service-test`.
- Without a stable candidate, or on failed verification, stale input or lock timeout, the affected default stays
  unchanged. Other roles still run and successful commits survive: `winter:component-test`.
- With no defaults, both scopes report that outcome and exit `0`. With configured defaults, offline checks and applies
  fail without requests. A mixed result retains successful rows and exits `1`: `winter:service-test`.
- A fetch warning and a default sync warning for one role both appear in order, without changing its successful result
  or hiding another role's error: `winter:unit-test`.
- The command note passes `winter:notes-check`.
