---
name: stage-roles
depends-on:
  - epic:fleet-cli-parity
  - epic:cli-context
  - epic:fleet-cli-release
code:
  - blizzard/tests/fleet-cli/handoff.py::check
---

# Verify selection in each caller's environment

Extend the [local staging procedure](../spec.md#system) for `product:stable-agent-commands` and
`engineering:role-selection` under `decision:winter-rebrand/client-first`.

## Change

- Compare compiler and launcher targets. A native match can run immediately; a mismatch requires a verified staged
  archive from `epic:fleet-cli-release`. Record the effective selection, digest and previous setting per role.
- Exercise the launcher from the actual worker directory and allowlisted environment as well as the operator shell.
  Document how to restore one role without replacing a published cache entry.

## Acceptance

- `fleet-cli:full` verifies each role alone, selection precedence, version, offline context and reversal with no public
  download. A missing selection or target mismatch leaves both roles' settings intact.
- `blizzard:component-test-scoped` checks launcher discovery with a service account and no interactive shell setup.
