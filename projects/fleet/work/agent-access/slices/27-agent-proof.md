---
name: agent-proof
external: github:c5xlabs/winter-fleet#3166
depends-on:
  - runner-cannot-serve
  - token-renewal
  - agent-trace
  - run-as-cadences
  - held-chunks
  - events-by-actor
---

# Prove an agent-operator end to end

Runs the whole path on a real hub and a real runner with the flag on: a graph that builds a change and then sets up a
cadence. No slice before it crosses both processes with the real hub issuing the token. It serves every requirement the
two must agree on. Spec [Flows](../spec.md#flows).

## Change

- A service scenario runs a hub with sign-in on, a runner, and a mock harness that runs hub commands in its sessions.
- The runner's machine holds a stored admin sign-in, so a session that fell back to it would show.

## Acceptance

- The build step's hub command is refused for want of access. The marked step creates a cadence, and the act names the
  agent, the identity, the chunk, and the person, never the stored admin (`blizzard:service-test-scoped`).
- After the step completes, its token answers `401 step-ended` (`blizzard:service-test-scoped`).
- The same work, taken by a runner whose host a contributor added, does the same (`blizzard:service-test-scoped`).
- The person is demoted while the chunk waits between steps: the next step starts, and is refused the act with the verb
  named (`blizzard:service-test-scoped`).
- The person is removed from the tenant: no further step starts (`blizzard:service-test-scoped`).
- The command's span and its hub request stand under the step in one trace (`blizzard:service-test-scoped`).
