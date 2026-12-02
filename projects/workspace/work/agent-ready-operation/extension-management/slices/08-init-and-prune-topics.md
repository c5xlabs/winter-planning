---
name: init-and-prune-topics
external: github:paul-gross/winter#578
depends-on:
  - exclude-block-events
  - exclude-lines-wiring
  - context-file
---

# State extension reconciliation in the `ws/init` and `ws/prune` topics

Brings the built-in guidance and the manual verification of `winter-workspace` up to what this epic's slices change: the
extension lines of each exclude block, `AGENTS.winter.md`, and the events that report them. Restates
[activation.md](../spec/activation.md), [exclude-lines.md](../spec/exclude-lines.md), and
[context-file.md](../spec/context-file.md), with the harness placement of [context-entry.md](../spec/context-entry.md),
for agents and contributors, under `decision:agent-ready-operation/extension-management/context-file-retention` and
`decision:agent-ready-operation/legacy-shim`. Serves `product:extension-reconciliation` and
`product:harness-context-entry`.

## Change

- `crates/core/topics/ws/init.md` gains what the standalone target now does for extensions:
  - each eligible block holds its path line, the skill and agent globs of an adopted extension's prefix, and its
    declared `[excludes]` lines; an opted-out repository's block keeps its path line alone;
  - a malformed `[excludes]` fails the run; another manifest failure is reported, and the block keeps its path line
    alone and `AGENTS.winter.md` its row at the kind's default;
  - `AGENTS.winter.md` holds one row per repository that delivers context, and a harness reads it only where the
    authored `AGENTS.md` imports it;
  - a run reports each exclude block and the context file it creates, updates, or removes, and nothing it leaves;
  - `adopt_extensions = "none"` leaves every block and the context file as they are;
  - withdrawing the last row leaves `AGENTS.winter.md` in place, and `CLAUDE.winter.md` is never touched: each is
    deleted by hand.
- `crates/core/topics/ws/prune.md`: the refresh after a removal keeps each block's globs and declared `[excludes]`
  lines, reports a manifest failure before its own line, and reports `excludes_updated` false when a declaration fails.
- `context/verification/matrix.md`, `workspace:manual-ws-init`, gains cases for an adopted extension's block and row,
  its opt-out, and a malformed `[excludes]`; `workspace:manual-ws-prune` gains the case of a refresh that keeps an
  extension's lines.

## Acceptance

- The topic build of `epic:agent-ready-operation/context-navigation` accepts both sources: every reference resolves, the
  coverage test passes, and the root stays within `engineering:agent-ready-operation/context-navigation/entry-size`.
- A component test: the text of `context ws/init` names `AGENTS.winter.md`, `adopt_extensions`, and `CLAUDE.winter.md`,
  and the text of `context ws/prune` names `[excludes]`.
- `workspace:manual-ws-init` and `workspace:manual-ws-prune`, with the new cases, end as they state.
- `cargo dev gate slice` exits 0.

## Out of scope

- Topics for skill and agent projection, override checks, and hooks: the epics that own them.
