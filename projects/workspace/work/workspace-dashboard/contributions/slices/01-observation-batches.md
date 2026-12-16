---
name: observation-batches
external: github:paul-gross/winter#826
depends-on:
  - epic:workspace-dashboard/actions
---

# Encode observation batches and isolate item failures

Build [Interfaces](../spec.md#interfaces) for `product:dashboard-contribution-outcomes` and
`engineering:dashboard-data-authority` under `decision:workspace-dashboard/plugin-protocol` using the
[shared envelope](../../../../delivered/workspace-dashboard/actions/spec.md#domain).

## Change

- Decode observer declarations and scope restrictions. Build ordered subjects from the accepted snapshot with host-owned
  reference maps, compact worktree payloads and bounded serial batches.
- Decode spans, empty results, private targets and failures without taking source or native status from a reply. Return
  per-item outcomes separately from batch errors. Do not schedule observers yet.

## Acceptance

- `workspace:unit-test`: environment and worktree subjects produce the expected identities; no absent worktree or
  partial environment is sent. Split at the byte limit, isolate an oversized subject and continue.
- `workspace:unit-test`: shuffled, unknown, duplicate and missing refs, empty spans, invalid tones and malformed
  envelopes cannot overwrite another item, owner or native mark.
