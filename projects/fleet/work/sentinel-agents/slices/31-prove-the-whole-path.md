---
name: prove-the-whole-path
external: github:c5xlabs/winter-fleet#3204
depends-on:
  - hold-opencode-two
  - queue-other-events
  - queue-interval-wakes
  - work-through-the-queue
  - own-commands
  - trace-model-runs
  - link-acts-to-turns
  - change-lifetime-scope
---

# Prove the rest of the path

Adds to the service suite what the first proof could not show: notes and reports, a queue worked through in one
conversation, every kind of event, and both harnesses that run sentinels. Covers the bullets of
`product:wake-react-stop`, `product:notes-between-wakes`, and `product:bounded-conversation` that cross the wire. Spec
[wakes.md](../spec/wakes.md) and [runner.md](../spec/runner.md).

## Change

- `blizzard-mock`'s Claude Code and OpenCode 2 can be scripted to save notes and report as a sentinel, beside what
  Claude Code's can already do.

## Acceptance

Each with `blizzard:service-test-scoped`:

- A routine raises two proposals; one sentinel accepts the first, leaves and reports the second, and stops, and its next
  wake knows what it left.
- A sentinel fed faster than it finishes rotates, misses no event, and never has two conversations open.
- A sentinel woken by an escalated chunk reads its conversations and creates a chunk for the fix.
- One conversation under each of Claude Code and OpenCode 2 runs, one whose harness reports a shell never starts, and a
  runner on OpenCode 1 is offered none.
