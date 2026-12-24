---
name: prove-the-whole-path
depends-on:
  - hold-claude-code
  - hold-opencode-one
  - hold-opencode-two
  - take-up-sentinels
  - own-commands
  - trace-model-runs
  - link-acts-to-turns
  - change-lifetime-scope
---

# Prove a sentinel end to end

Runs a sentinel through a real hub and runners with the mock harnesses, with the flag on. Covers the bullets of
`product:wake-react-stop`, `product:exclusive-role`, and `product:event-time-limit` that cross the wire. Spec
[wakes.md](../spec/wakes.md) and [runner.md](../spec/runner.md).

## Change

- `blizzard-mock`'s harnesses can be scripted to run `winter hub` commands, save notes, report, stall, and fail to start
  as a sentinel.
- Adds a service suite that starts its hub with the `sentinels` override on. The default suites stay as they are.

## Acceptance

Each with `blizzard:service-test-scoped`:

- A routine raises two proposals; one sentinel accepts the first, leaves and reports the second, and stops, and its next
  wake knows what it left.
- A runner killed after its sentinel accepted a proposal: the proposal stays accepted, another runner goes on with the
  next event, and the first, back again, is refused.
- An event that stalls is stopped at its limit and the next one starts.
- Five events wait through an expired sign-in and all run once it is renewed.
- A sentinel fed faster than it finishes rotates, misses no event, and never has two conversations open.
- A sentinel woken by an escalated chunk reads its conversations and creates a chunk for the fix.
- One conversation under each of the three harnesses runs, and one whose harness reports a shell never starts.
