---
name: runner-judgement-tuning
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/leases/elicitation.py::PendingElicitation
  - blizzard/src/blizzard/runner/lifecycle/judgement/collect.py::ElicitationExit
  - blizzard/src/blizzard/runner/lifecycle/judgement/judgement.py::elicitation_still_pending
  - blizzard/src/blizzard/runner/lifecycle/judgement/internal/subprocess_check_runner.py::SubprocessCheckRunner
  - blizzard/src/blizzard/runner/loop_wiring.py::LoopContextFactory
external: github:paul-gross/blizzard#2780
---

# Runner judgement tuning

Makes how long a lost verdict request may go before it is relaunched or given up, and how much check output the judge
sees, runner settings ([inventory.md](../spec/inventory.md) §Runner). Delivers part of `product:constants-promoted` and
`engineering:one-read-path`.

## Change

- `runner[].judgement.verdict_stale_after_seconds` (default `900`) and `runner[].judgement.check_output_chars` (default
  `4000`), `pass` `INTEGER` keys. Each key is declared in `runner/config_keys.py`, parsed in
  `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, exported to
  `contracts/config/host.json`, and given its account in `docs/deployment/runner-settings.md`, a row in the knob list,
  and a change note (`engineering:knob-account`).
- `PendingElicitation.stale` and `pending` take the threshold from their callers, which read it from the runner's
  config; `SubprocessCheckRunner`, built per `LoopContext` by `LoopContextFactory`, takes the tail length.

## Acceptance

- A verdict request older than the configured value is relaunched or given up: `blizzard:unit-test-scoped`.
- A check's evidence keeps the configured number of trailing characters: `blizzard:unit-test-scoped`.
- No code reference to `ELICITATION_STALENESS_THRESHOLD`, `_TAIL_MAX_CHARS` remains, and comments and tests naming it
  are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
