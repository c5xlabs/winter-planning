---
name: graph-scenarios
external: github:paul-gross/winter#705
depends-on:
  - graph-command
---

# Recorded scenarios of `winter graph`

Records `winter graph` and `winter graph --json` against the reference tool and replays them against the binary, proving
the `--json` object of [spec.md](../spec.md) and every exit under `decision:functional-parity`. Delivers the
reference-parity half of `product:declared-module-dependencies`, `product:dependency-query-consumption`, and
`product:dependency-evidence-completeness`. A module the reference reads and `load_manifest` refuses is a registered
deviation of `decision:agent-ready-operation/extension-declarations/manifest-policy`.

## Change

- Scenarios under `scenarios/graph/`, recorded with `cargo dev record`, over fixture workspaces whose standalones clone
  fixture remotes holding a `winter-ext.toml`.
- A scenario whose fixture declares `[provides]` in a manifest carries
  `[deviation] decision = "decision:agent-ready-operation/extension-declarations/manifest-policy"` and its `expected/`.
- No production code changes.

## Acceptance

- `graph` scenarios (`workspace:scenario`), each with a `--json` step whose stdout is compared as JSON
  (`stdout = "json"`) and a listing step, whose text replay does not compare, so it pins the exit code and an unchanged
  tree: no extension; two modules with and without `requires`, one naming an uninstalled module;
  `requires = ["a", "", 1]` and `requires = "x"`; a project extension beside a standalone; a repository declared as both
  a project and a standalone; a repository declared with `extension = false`; `adopt_extensions = "none"` with a
  manifest-bearing standalone; a manifest that does not parse; a configuration that does not load; a module declaring
  `[provides]`, with its deviation; a module whose manifest has `hooks = 1`, with its deviation under the same decision.
- `cargo dev gate full` exits 0 (`workspace:full-gate`).
