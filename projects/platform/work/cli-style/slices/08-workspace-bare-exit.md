---
name: workspace-bare-exit
depends-on:
  - workspace-conform
code:
  - winter-workspace/crates/core/src/termination.rs::Termination
  - winter-workspace/crates/core/src/topics.rs::ContextError
---

# Breaking: exit 0 for a bare command, 2 for an unknown guide

Repository: `c5xlabs/winter-workspace`. **Breaking, not approved, and not to be filed or started without the product
owner's yes** in `decision:cli-style/bare-command`. If approved, it targets Winter Workspace 0.2.0 at the earliest.
`winter workspace` and a group such as `winter workspace env` print their help on stderr and exit 2 when no command
follows, where the launcher, the hub client, and the runner client print it on stdout and exit 0. An unknown guide exits
1 here and 2 there. Completes `product:existing-calls-keep-working`.

## Change

- A bare root or group prints its help on stdout and exits 0.
- `context` with an unknown topic exits 2.
- The `exit-codes` guide says both, and the check runs with nothing skipped.

## Acceptance

- `winter workspace`, `winter workspace env`, and their `--help` forms print the same bytes on stdout with exit 0
  (`workspace:component-test`, `workspace:scenario`).
- `winter workspace context nope` exits 2 with nothing on stdout (`workspace:component-test`).
- The commit is marked breaking, and its note says what a script that tests for these codes must change
  (`workspace:notes`).
