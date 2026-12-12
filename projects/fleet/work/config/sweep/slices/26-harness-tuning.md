---
name: harness-tuning
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/selftest/checks.py::Spawn
  - blizzard/src/blizzard/runner/harness/claude_code/section.py::ClaudeCodeSectionKind
  - blizzard/src/blizzard/runner/harness/claude_code/declaration.py::ClaudeCodeDeclaration
  - blizzard/src/blizzard/runner/harness/claude_code/transcript.py::ClaudeCodeTranscriptSource
external: github:paul-gross/blizzard#2782
---

# Harness tuning

Makes the session-id wait, Claude Code's fallback model, and its transcript read limits runner settings
([inventory.md](../spec/inventory.md) §Harness). Delivers part of `product:constants-promoted` within
`decision:config/sweep/adapter-reach`.

## Change

- `runner[].harness.identity_timeout_seconds`, a `pass` `NUMBER`, default `60.0`, read by `Spawner` in place of
  `DEFAULT_IDENTITY_AWAIT_TIMEOUT_SECONDS`; the selftest, which has no runner settings, reads the key's declared
  default. It is declared in `runner/config_keys.py`, parsed in `runner/host_config.py::_own_tables` onto
  `RunnerConfig`, projected in `settings_values()`, carried to `LoopConfig` by `LoopContextFactory.build`, exported to
  `contracts/config/host.json`, and given its account in `docs/deployment/runner-settings.md`, a row in the knob list,
  and a change note (`engineering:knob-account`).
- `runner[].claude_code.default_model` and `runner[].claude_code.transcript.max_file_bytes`, `.max_batch_bytes`, and
  `.context_tail_bytes` are `session` keys declared in `ClaudeCodeSectionKind.keys` and parsed by its `parse` onto
  `ClaudeCodeSection`, the harness-section seam `runner/config_keys.py` composes. `ClaudeCodeDeclaration.assemble`
  passes them to `ClaudeCodeAdapter(model=...)` and `ClaudeCodeTranscriptSource`. A change builds a new harness set; a
  running worker keeps the one it launched under. `default_model` is the binding default `epic:config/model-resolution`
  plans to report as `adapter-fallback`. Each is exported to `contracts/config/host.json` and given its account in
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note.

## Acceptance

- A spawn waits the configured time for a session id, and the selftest waits the declared default:
  `blizzard:unit-test-scoped`.
- With nothing naming a model, a Claude Code launch passes the configured default to `--model`:
  `blizzard:unit-test-scoped`.
- Transcript reads stop at the configured limits: `blizzard:unit-test-scoped`.
- No code reference to `DEFAULT_IDENTITY_AWAIT_TIMEOUT_SECONDS`, `DEFAULT_WORKER_MODEL`, `MAX_FILE_BYTES`,
  `MAX_BATCH_BYTES`, `CONTEXT_TAIL_BYTES` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
