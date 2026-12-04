---
name: runner-judgement-tuning
code:
  - blizzard/src/blizzard/runner/leases/elicitation.py::PendingElicitation
  - blizzard/src/blizzard/runner/lifecycle/judgement/collect.py
  - blizzard/src/blizzard/runner/lifecycle/judgement/judgement.py
  - blizzard/src/blizzard/runner/lifecycle/judgement/internal/subprocess_check_runner.py::CheckOutput
  - blizzard/src/blizzard/runner/loop_wiring.py::LoopContextFactory
---

# Runner judgement tuning

Makes how long a lost verdict request may go before it is relaunched or given up, and how much check output the judge
sees, runner settings ([inventory.md](../spec/inventory.md) §Runner). Delivers part of `product:constants-promoted` and
`engineering:one-read-path`.

## Change

- `runner[].judgement.verdict_stale_after_seconds` (default `900`) and `runner[].judgement.check_output_chars` (default
  `4000`), `pass` `INTEGER` keys. Each key is declared in `runner/config_keys.py`, parsed in
  `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, carried to `LoopConfig` by
  `LoopContextFactory.build`, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- `PendingElicitation.stale` and `pending` take the threshold from their callers, which hold `ctx`;
  `SubprocessCheckRunner`, built per `LoopContext`, takes the tail length.

## Acceptance

- A verdict request older than the configured value is relaunched or given up: `blizzard:unit-test-scoped`.
- A check's evidence keeps the configured number of trailing characters: `blizzard:unit-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
