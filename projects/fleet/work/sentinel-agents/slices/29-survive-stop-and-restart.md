---
name: survive-stop-and-restart
depends-on:
  - send-turns-and-usage
  - work-through-the-queue
code:
  - blizzard/src/winter_fleet/runner/lifecycle/restart_resume.py::RestartResume
---

# Stop and restart cleanly

Ends a runner's conversations when it stops, and clears up those a crash left. Delivers the lost-runner cases of
`product:exclusive-role` and `product:event-time-limit` on the runner. Spec
[runner.md](../spec/runner.md#stopping-and-restarting).

## Change

- Asked to stop, a runner takes no more, lets a turn end within `shutdown_drain_seconds`, and otherwise kills it and
  ends the conversation as `runner-stopped`.
- At start it kills a surviving process group it recorded, checked by pid and start time, and ends each conversation its
  store holds open. None is resumed. Unsent turns are sent.

## Acceptance

- A crash at each registered point of the driver leaves, after a restart, no session running, no directory, and the
  conversation ended (`blizzard:crash-sweep-ci`).
- A process that reused the pid is left alone (`blizzard:component-test-scoped`).
- A turn that ends during the drain is closed as finished (`blizzard:component-test-scoped`).
