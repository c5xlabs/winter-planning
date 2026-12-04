---
name: reference-scenarios
external: github:paul-gross/winter#577
depends-on:
  - exclude-block-events
  - exclude-lines-wiring
  - context-file
---

# Recorded scenarios of a changing extension set

Records bare `ws init` and `ws prune` with fixture extensions against the reference tool and replays them against the
binary, proving [activation.md](../spec/activation.md), Flows, Changing the set, and the end-to-end paths of
`product:extension-reconciliation` under `decision:functional-parity`. Each registered deviation of this epic carries
its decision and expected result: `decision:agent-ready-operation/reconciliation-report`,
`decision:agent-ready-operation/extension-management/context-file-retention`,
`decision:agent-ready-operation/legacy-shim`, and `decision:reference-crashes`.

## Change

- Scenarios under `scenarios/ws-init/` and `scenarios/ws-prune/`, recorded with `cargo dev record`, whose fixture
  extensions hold a `winter-ext.toml` that loads, an entry file, and no skills, agents, or hooks, and whose
  configuration declares no agent model override. The reference's skill and agent passes, retraction, override check,
  and workspace hook then write nothing and report nothing (`modules/workspace/extension_skill_install.py`,
  `agent_install.py`, `extension_hook_service.py`), so the binary without
  `epic:agent-ready-operation/harness-projection`, `epic:agent-ready-operation/agent-model-resolution`, or
  `epic:agent-ready-operation/executable-extensions` matches it; a recording that still shows one of their events is cut
  down until it does not. A manifest that fails to load is reported by those steps too (activation.md, Non-failing
  RepoError events), so no fixture holds one.
- A scenario names at most one decision. A step whose events differ from the reference under a decision the scenario
  does not name, such as `exclude_block_created`, reports in text, which replay does not compare; its exit code and
  state still are.
- No production code changes.

## Acceptance

- `ws-init` scenarios, each equal to the reference, or registered under `reconciliation-report` with its `expected/`
  where a compared step changes an exclude block:
  - the four columns of Changing the set: adding `kit`, an unchanged repeat, `extension = false` on `kit`, and its entry
    removed, each step's events as the flow gives them. Beside `kit` the fixture declares a context-only project whose
    row renders in every step and which has no exclude block, so the opt-out and the removal rewrite `AGENTS.winter.md`
    as the reference does, and the removal's exclude detail is `cleared`;
  - `adopt_extensions = "none"` after a run under `winter`: every block and `AGENTS.winter.md` stay as they were;
  - `load = "none"` on an extension's entry: no row, while its block holds its globs;
  - a context-only project with `load = "lazy"` and an entry: its `Project` row, since the context file routes by the
    path under `projects/` (context-file.md, Rows);
  - a project extension with `load = "eager"`: the `RepoError`, its project row, and exit 0.
- A `ws-prune` scenario: `--force` with an extension declared keeps its block's globs and declared lines.
- Deviation scenarios under `context-file-retention`, each starting from an `AGENTS.winter.md` that a declared
  repository no longer renders a row into: an `extension = false` standalone, and a standalone without a manifest under
  `winter`; the file keeps its bytes where the reference removes it.
- A deviation scenario under `legacy-shim`: a `CLAUDE.winter.md` at the root keeps its bytes where the reference removes
  it.
- A deviation scenario under `reference-crashes`: an `AGENTS.winter.md` that is not UTF-8 gives the `RepoError` and exit
  1, where the reference stops with an uncaught error.
- `cargo dev gate full` exits 0.

## Out of scope

- Scenarios with skills or agents: `epic:agent-ready-operation/harness-projection`.
- A recorded `ws init` over a manifest that is not TOML or whose `[excludes]` is malformed: the reference reports the
  failure from the skill and agent passes and the hook dispatch as well, so such a scenario waits for
  `epic:agent-ready-operation/harness-projection` and `epic:agent-ready-operation/executable-extensions`. Here the
  component tests of `exclude-lines-wiring` and `context-file` cover those paths.
