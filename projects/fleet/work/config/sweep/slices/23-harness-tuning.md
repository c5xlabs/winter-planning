---
name: harness-tuning
code:
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/harness/claude_code/section.py::ClaudeCodeSectionKind
  - blizzard/src/blizzard/runner/harness/claude_code/declaration.py::ClaudeCodeDeclaration
  - blizzard/src/blizzard/runner/harness/claude_code/transcript.py::ClaudeCodeTranscriptSource
---

# Harness tuning

Makes the session-id wait, Claude Code's fallback model, and its transcript read limits runner settings
([inventory.md](../spec/inventory.md) §Harness). Delivers part of `product:constants-promoted` within
`decision:config/sweep/adapter-reach`.

## Change

- `runner[].harness.identity_timeout_seconds`, a `pass` `NUMBER`, default `60.0`, read by `Spawner` in place of
  `DEFAULT_IDENTITY_AWAIT_TIMEOUT_SECONDS`.
- `runner[].claude_code.default_model` and `runner[].claude_code.transcript.max_file_bytes`, `.max_batch_bytes`, and
  `.context_tail_bytes`, `session` keys on `ClaudeCodeSection`, passed by `ClaudeCodeDeclaration.assemble` to
  `ClaudeCodeAdapter(model=...)` and `ClaudeCodeTranscriptSource`. A change builds a new harness set; a running worker
  keeps the one it launched under.
- Every key is declared in `runner/config_keys.py`, parsed in `runner/host_config.py::_own_tables` onto `RunnerConfig`,
  projected in `settings_values()`, carried to `LoopConfig` by `LoopContextFactory.build`, exported to
  `contracts/config/host.json`, and given its account in `docs/deployment/runner-settings.md`
  (`engineering:knob-account`), with a change note.

## Acceptance

- A spawn waits the configured time for a session id: `blizzard:unit-test-scoped`.
- With nothing naming a model, a Claude Code launch passes the configured default to `--model`:
  `blizzard:unit-test-scoped`.
- Transcript reads stop at the configured limits: `blizzard:unit-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
