---
name: shell-lease
depends-on: [node-mode]
code:
  - blizzard/src/blizzard/runner/lifecycle/attempt.py::Attempt
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/lifecycle/drain.py::OutboundDrain
  - blizzard/src/blizzard/runner/lifecycle/model.py::reap_move
  - blizzard/src/blizzard/runner/lifecycle/advance.py::AdvanceSweep
---

# Track a sessionless lease through mint and recovery

Build the [Lease protocol](../spec/execution.md#lease-protocol) for `product:runner-modes` under
`engineering:failure-boundary` and `engineering:mode-compatibility`.

## Change

- Record rejection and retry accounting in the lease section routed from `blizzard-context:/domain/execution.md` with
  the mint and crash cases below.

- Add runner-scoped attempt events, migration, mint acknowledgement handling and phase derivation.
- Isolate each shell mint in the outbound FIFO. Dispatch retries to a new sessionless mint before agent preparation.
- Introduce a test-fenced `shell` scenario in `tests/crash/test_kill9_sweep.py` using isolated leased fixtures without
  production mint. Enumerate the mint-response-before-ack point in the registry and shell CI subset
  (`bzh:crash-point-registry`). Extend the full sweep by family, independent of CI selection.
- Teach REAP, ADVANCE and recovery to distinguish waiting, rejected, running and submitted shell leases without invoking
  agent liveness or session logic. Leave execution unadvertised.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_mint.py`): lost transport leaves the
  mint buffered; only confirmed admission permits a plan. Denied and ended-route events close once across restarts,
  charging retries only for live failures.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_mint.py`,
  `src/blizzard/runner/store/migrations/tests/`): migration round-trips with no active shell leases; pending submissions
  outrank reaping. Missing cleanup proof quarantines the environment.
- `blizzard:unit-test-scoped` (`tests/unit/runner/lifecycle/test_shell_phase.py`): no agent PID, model or session is
  needed to retain a responsive shell lease.
- `blizzard:crash-sweep-ci`: lose a denied mint response with a later fact queued. The later sequence cannot mask the
  denial; one bounded retry mints a fresh shell epoch without agent preparation.
