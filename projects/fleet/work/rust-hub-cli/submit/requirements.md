# Prepare and admit work

For `epic:rust-hub-cli/submit`.

## Preserve the identity of submitted work (product:submit-parity)

A batch of pointers creates exactly one chunk. The caller receives its ID and project or a reason the batch failed.

Acceptance:

- An agent can mix `source:ref`, `source#ref` and work-item URLs. The Hub infers a single shared project or asks the
  agent to name one. An occupied pointer identifies its owning chunk.
- Editing an item preserves untouched fields. Grouping, dependency changes, promotion and demotion preserve the
  surviving chunk identity and placement.
- Deletion asks for confirmation unless `--yes` is supplied and refuses a chunk another chunk depends on. A lost
  response does not trigger a second submission.
