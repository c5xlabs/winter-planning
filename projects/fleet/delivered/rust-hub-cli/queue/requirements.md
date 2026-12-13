# Inspect work and order both queues

For `epic:rust-hub-cli/queue`.

## Keep visible and actual positions aligned (product:queue-parity)

Agents can inspect fleet status, work items and landing flows, then place work in the backlog or ready queue.

Acceptance:

- Multi-page results preserve server ordering and whole-list positions. An empty result differs from an inaccessible
  list or a failed later page.
- A numeric position counts from zero across the whole list. `--gap` requires two neighbors that still touch.
  `--between` permits intervening entries. An invalid placement leaves the order untouched.
- Chunk detail identifies the current node, holder and blockers. `chunk pm` returns the work items and warns on stderr.
  A flow identifies the active turn, waiting chunks and last recorded verdict.
