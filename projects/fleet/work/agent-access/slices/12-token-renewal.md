---
name: token-renewal
external: github:c5xlabs/winter-fleet#3143
depends-on:
  - agent-launch
  - runner-features
code:
  - blizzard/src/winter_fleet/runner/lifecycle/registration.py::Registration
  - blizzard/src/winter_fleet/runner/lifecycle/advance.py::AdvanceSweep
---

# Keep the token alive while the step runs

Renews a running session's token, and lets the runner declare `hub-access`, which it may once it can serve a step from
start to end. Delivers the rest of `product:scoped-credential` on the runner. Spec
[Runner and hub](../spec.md#runner-and-hub) and [Which runners may take it](../spec.md#which-runners-may-take-it).

## Change

- While a session with a token runs, the runner renews it every 5 minutes, and goes on trying when the hub is
  unreachable.
- A refused renewal stops the renewing and leaves the session to the passes that already end it.
- While `agent-access` is on, registration declares `hub-access`; while it is off, the field is not sent.

## Acceptance

- Renewals come every 5 minutes of the runner's clock, stop when the session exits, and resume after an outage longer
  than the token's life (`blizzard:component-test-scoped`).
- A restarted runner that finds the session still running goes on renewing its token, without reading one from disk
  (`blizzard:component-test-scoped`).
- The registration body holds the feature only with the flag on (`blizzard:component-test-scoped`).
- Against the mock hub, a step longer than 15 minutes of mock time keeps its access (`blizzard:service-test-scoped`).
