---
name: chunk-control-tools
depends-on:
  - mcp-endpoint
  - shared-chunk-acts
---

# Tools that control a chunk

Adds the seven `chunk:control` tools ([Tools](../spec.md#tools)), through the functions the board's routes call.
Delivers the moving-along part of `product:work-tools` and the record of `product:connection-acts`.

## Change

- `promote_chunk`, `pause_chunk`, `resume_chunk`, `stop_chunk`, `complete_chunk`, `requeue_chunk`, and `restart_chunk`
  act and publish as the board does. `stop_chunk` and `restart_chunk` are hinted as destructive, and the others as not.
- Every act is recorded with the connection, the app's name, the identity, and the person. The board's detail of a chunk
  shows them.

## Acceptance

- A connection as `contributor` across the tenant requeues a stalled chunk in either of two projects, and restarts an
  escalated one at the step it stopped on (`blizzard:component-test-scoped`).
- A chunk promoted through a connection answers to the person who approved it, and its acts name `grok-bot`, the app,
  and that person (`blizzard:component-test-scoped`); its detail on the board shows the same (`web:unit-test-scoped`).
- A domain refusal comes back as the tool's error in the board's words (`blizzard:component-test-scoped`).
- A board open beside the act updates without a reload (`blizzard:service-test-scoped`).
