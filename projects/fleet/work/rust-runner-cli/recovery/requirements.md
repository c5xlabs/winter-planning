# Recover a session held on a runner

For `epic:rust-runner-cli/recovery`.

## Preserve a held session (product:recovery-parity)

An operator can intervene without moving the chunk back to the Hub queue.

Acceptance:

- Transcript reads identify the segment and show its turns. A trace dry run counts without exporting. An interrupted
  replay names the first window to retry.
- A refused takeover never launches a session. A successful one ends on normal exit or interruption. `--force` permits
  taking over from a running worker. `--end` closes an open takeover without starting a session.
- Requeue keeps the current node, claim and retry budget. A pending repeat has no additional effect and an open takeover
  blocks requeue.
