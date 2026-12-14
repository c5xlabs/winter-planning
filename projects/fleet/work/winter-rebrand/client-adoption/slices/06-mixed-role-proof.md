---
name: mixed-role-proof
depends-on:
  - switch-producers
code:
  - blizzard/tests/service/fleet/fleet-cli.spec.ts
---

# Compare complete workflows with each role switched

Exercise the [four client pairings](../spec.md#flows) for `product:stable-agent-commands`, `product:worker-entry` and
`engineering:role-selection` under `decision:winter-rebrand/client-first`, as the isolated proof that live activation
waits on.

## Change

- Extend the installed-client fixture through ingest, assignment, question, answer, resume and published output. Capture
  hook receipt separately from process status.
- Start each pairing with a Python-created saved login on an authenticated fixture and a separate, logged-out worker
  home. Compare arguments, streams, status, tenant, project, principal and durable effects with the Python baseline.

## Acceptance

- `fleet-cli:full` confirms reuse without login, one answer and one published output per pairing. An expired session and
  a refused lease produce no mutation. Neither these failures, missing clients nor lost replies cause replay or fallback
  to another principal.
- `fleet-cli:full` fails a pairing whose hook receipt is missing even when the worker's step succeeds.

## Out of scope

- Draining hosts, deploying under the hold and publishing operator-facing producers: `activate-producers`.
