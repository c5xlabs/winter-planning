---
name: check-supervisor
depends-on: [worktree-selection]
code:
  - blizzard/src/blizzard/runner/environments/provider.py::IWorkspaceProvider
---

# Supervise commands and retain bounded tails

Implement the process portion of [Flows](../spec/execution.md#flows) for `product:output-tail` and
`product:execution-location` under `engineering:bounded-capture` and `engineering:failure-boundary`.

## Change

- Supply provider execution with a start barrier, ownership pipe, timeout, per-command cleanup and attempt receipt.
- Bound each stream independently. Return captured exits to the caller without agent credentials or stream logging.

## Acceptance

- `blizzard:unit-test-scoped` (`tests/unit/runner/process/test_check_tail.py`): cover 8,191/8,192/8,193 bytes, split
  UTF-8, invalid bytes and independent flags.
- `blizzard:component-test-scoped` (`tests/component/runner/process/test_check_supervisor.py`): simultaneous 1 GiB
  streams without newlines retain the same bounded buffers as 1 MiB, preserve final markers and create no full spool or
  raw log.
- `blizzard:component-test-scoped` (`tests/component/runner/process/test_check_supervisor.py`): timeout, cancellation
  and control EOF clean up a detached descendant holding pipes. Unproven cleanup prevents reuse. Distinguish spawn
  failure, signal exit and shell exit 127.
- `blizzard:component-test-scoped` (`tests/component/runner/environments/test_check_spawn.py`): inspect child
  environment for absence of route, hub and submission secrets. Replace a binding after preflight and prove no spawn
  occurs.
