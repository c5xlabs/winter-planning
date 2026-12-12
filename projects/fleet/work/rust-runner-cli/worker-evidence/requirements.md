# Read evidence within an assigned run

For `epic:rust-runner-cli/worker-evidence`.

## Bound evidence to a lease (product:worker-evidence-parity)

An assigned worker can read evidence without supplying a tenant, project or operator session.

Acceptance:

- The finding set answered by a chunk stays distinct from the routine’s finding bucket. Proposal state and scope
  visibility retain their filters.
- Occurrence counts and spend queries retain UTC bounds, supported grouping, limits and JSON shapes. Empty rows remain a
  successful result.
- An inaccessible finding or expired lease cannot trigger a broader Hub query.
