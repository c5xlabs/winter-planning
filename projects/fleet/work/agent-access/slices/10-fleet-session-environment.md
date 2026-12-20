---
name: fleet-session-environment
depends-on:
  - acts-on-hub-nodes
code:
  - blizzard/src/blizzard/runner/process/child_env.py::ChildEnv
  - blizzard/src/blizzard/runner/harness/harness_shared.py::build_identity_env
  - blizzard/src/blizzard/runner/lifecycle/takeover.py::bounded_takeover_env
---

# Mark every session the fleet launches

Sets `BLIZZARD_FLEET` in everything a runner launches for a step, and removes a hub credential or address it inherited.
With `fleet-session-cli`, a builder can no longer act as whoever is signed in on the machine (`product:work-identity`).
Spec [Environment of a session](../spec.md#environment-of-a-session).

## Change

- While `agent-access` is on, workers, judges, checks, and shell steps get `BLIZZARD_FLEET=1` and lose
  `BLIZZARD_HUB_TOKEN`, `BZ_HUB_URL`, and `BZ_HUB_TENANT`, after the `[worker]` overlay is applied.
- A takeover's shell gets none of the four, so the person in it acts with their own sign-in.
- While the flag is off every environment is what it is today.

## Acceptance

- For each kind of process, the built environment holds the mark and none of the three names, inherited or set by the
  overlay (`blizzard:unit-test-scoped`).
- A takeover's environment holds none of the four (`blizzard:unit-test-scoped`).
- A launched check and a launched worker see those environments, and with the flag off see today's
  (`blizzard:component-test-scoped`).
