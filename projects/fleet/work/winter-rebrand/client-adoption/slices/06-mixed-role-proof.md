---
name: mixed-role-proof
depends-on:
  - writer-hold
  - switch-producers
  - refresh-hooks
---

# Compare complete workflows with each role switched

Exercise the [four client pairings](../spec.md#flows) for `product:stable-agent-commands`, `product:worker-entry` and
`engineering:role-selection` under `decision:winter-rebrand/client-first`, then gate live activation on them.

## Change

- Extend the installed-client fixture through ingest, assignment, question, answer, resume and published output. Capture
  hook receipt separately from process status.
- Start each pairing with a Python-created saved login on an authenticated fixture and a separate, logged-out worker
  home. Compare arguments, streams, status, tenant, project, principal and durable effects with the Python baseline.
- Gate operator activation on this isolated proof. Extend the operator procedure to drain every participating host,
  deploy under hold, refresh installed hooks and recheck issued work before publishing and restoring availability.
- Configure `hold.directory` in the managed deployment definitions once a hub build carrying the hold is pinned.

## Acceptance

- `fleet-cli:full` confirms reuse without login, one answer and one published output per pairing. An expired session and
  a refused lease produce no mutation. Neither these failures, missing clients nor lost replies cause replay or fallback
  to another principal.
- Extend `blizzard:service-test-scoped` to exercise the activation procedure with active work across projects. A timeout
  postpones deployment without interrupting a worker. On success, require fresh hold acknowledgement, verified effective
  hooks and restored prior pauses before recording adoption.
- Extend `blizzard-infra:updater-smoke` to exercise the directory across recreation. An unavailable request or stale
  process acknowledgement cannot authorize the switch.
