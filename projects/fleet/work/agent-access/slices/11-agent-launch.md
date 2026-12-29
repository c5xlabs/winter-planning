---
name: agent-launch
external: github:c5xlabs/winter-fleet#3143
depends-on:
  - step-tokens
  - session-separation
  - fleet-session-environment
code:
  - blizzard/src/winter_fleet/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/winter_fleet/runner/lifecycle/dormant.py::DormantSession
  - blizzard/src/winter_fleet/runner/hub/client.py::IHubClient
---

# Launch an agent-operator with its token

Makes the runner ask for a step's token before it mints a lease, and launch the session with it. Delivers the runner's
part of `product:work-identity` and `product:scoped-credential`. Spec [Flows](../spec.md#flows) and
[Runner and hub](../spec.md#runner-and-hub).

## Change

- For a node that acts on the hub, the runner asks for access before each launch and each resume of a dormant session,
  then sets `WH_TOKEN`, `WH_URL`, and `WH_TENANT` after the `[runner.worker]` overlay.
- On `404 no-hub-access` it launches a builder. On `409 person-left` it launches nothing and asks for the envelope at
  the next tick. On `409 route-lost` the held-chunk pass lets the chunk go.
- When the hub cannot be reached it mints no lease and tries again at the next tick.
- The token is held in memory only. The node's judge, checks, and shell commands are launched as a builder's.
- No runner declares `hub-access` yet, so no hub offers it this work.

## Acceptance

- Each answer leads to its stated outcome, and an unreachable hub spends no attempt (`blizzard:component-test-scoped`).
- The agent's environment holds the token and the hub's address even when the overlay sets `WH_URL` or its former name;
  its judge's and checks' do not (`blizzard:component-test-scoped`).
- A dormant session resumes with a new token (`blizzard:component-test-scoped`).
- A crash between the request and the spawn leaves no token on disk, and the restarted runner asks again
  (`blizzard:crash-sweep-ci`).
- Against the mock hub, a running runner launches an agent with the token it was issued
  (`blizzard:service-test-scoped`).
