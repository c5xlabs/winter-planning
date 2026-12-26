---
name: fleet-session-environment
external: github:c5xlabs/winter-fleet#3084
depends-on:
  - acts-on-hub-nodes
code:
  - blizzard/src/winter_fleet/runner/process/child_env.py::ChildEnv
  - blizzard/src/winter_fleet/runner/harness/session_settings.py::SessionEnvironment
  - blizzard/src/winter_fleet/runner/harness/wiring.py::worker_env_refusal
  - blizzard/src/winter_fleet/runner/harness/opencode_v2/drive.py::TurnDriver
  - blizzard/src/winter_fleet/runner/harness/opencode_v2/attend.py::SessionHandover
  - blizzard/src/winter_fleet/runner/harness/opencode_v2/compatibility/rows.py::DECLARED_DEGRADATIONS
  - blizzard/src/winter_fleet/runner/lifecycle/takeover.py::bounded_takeover_env
---

# Mark every session the fleet launches

Sets `WR_FLEET` in everything a runner launches for a step, and removes a hub credential or address it inherited. With
`fleet-session-cli`, a builder can no longer act as whoever is signed in on the machine (`product:work-identity`). Spec
[Environment of a session](../spec.md#environment-of-a-session).

## Change

- While `agent-access` is on, workers, judges, checks, and shell steps get `WR_FLEET=1` and lose `WH_TOKEN`, `WH_URL`,
  `WH_TENANT`, and the last two's former names, after the `[runner.worker]` overlay is applied.
- The overlay may not state `WR_FLEET` or `WH_TOKEN`. The mark does not join `IDENTITY_VARIABLES`.
- A takeover's shell gets none of them, so the person in it acts with their own sign-in.
- The OpenCode 2 driver applies the step's environment to each subagent's session with the rules, and again to those a
  resumed session holds. `SessionHandover` replaces the environment of a session taken over and of its subagents'. The
  binding's declared degradation says what remains, the gap in `decision:agent-access/subagent-window`.
- While the flag is off every environment is what it is today.

## Acceptance

- For each kind of process, the built environment holds the mark and none of the removed names, inherited or set by the
  overlay, and an overlay that states `WR_FLEET` or `WH_TOKEN` is refused at its line (`blizzard:unit-test-scoped`).
- A takeover's environment holds none of them (`blizzard:unit-test-scoped`).
- On OpenCode 2, a new subagent and one from an earlier turn are given the environment of the turn that runs, and a
  session taken over holds neither the mark nor a token, nor do its subagents (`blizzard:component-test-scoped`).
- A launched check and a launched worker see those environments, and with the flag off see today's
  (`blizzard:component-test-scoped`).
