---
name: space-scenarios
external: github:paul-gross/winter#730
depends-on:
  - space-command
---

# Recorded scenarios of `winter space`

Records `winter space KIND` against the reference tool and replays it against the binary. `winter space` writes text,
which replay does not compare, so the scenarios pin its exit and that it leaves the tree unchanged, under
`decision:functional-parity`; the printed path is proven by the component tests of `space-command`. Delivers the
reference-parity exits of `product:artifact-destination` and `product:artifact-kind-safety`, and the unchanged tree of
`product:artifact-materialization-ownership`. The refused trailing line break is a registered deviation of
`decision:agent-ready-operation/artifact-space/kind-line-break`.

## Change

- Scenarios under `scenarios/space/`, recorded with `cargo dev record`.
- The trailing-line-break scenario carries
  `[deviation] decision = "decision:agent-ready-operation/artifact-space/kind-line-break"` and its `expected/`: exit 1.
- No production code changes.

## Acceptance

- `space` scenarios (`workspace:scenario`): no `[space]`; a relative root and a relative kind; an absolute kind; a kind
  of `./a//b/`; a kind of `../out`; a local `[space]` replacing a shared one with kinds; refused kinds `../x`, `.x`,
  `a/b`, `é`, and the empty kind; a kind ending in a line break, with its deviation; a configuration that does not load.
- `cargo dev gate full` exits 0 (`workspace:full-gate`).
