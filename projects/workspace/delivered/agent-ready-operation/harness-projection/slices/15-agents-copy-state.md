---
name: agents-copy-state
external: github:paul-gross/winter#602
depends-on:
  - epic:agent-ready-operation/agent-model-resolution
  - agent-copy-render
---

# Installed-copy state in `winter agents`

Adds each agent cell's installed-copy state to `winter agents`: `on_disk` in the `--json` document and a `[stale]` or
`[missing]` marker in the human table, compared as `ws init` would write the copy. Builds [drift.md](../spec/drift.md),
Copy state in `winter agents`, on the command node and `matrix::build` of
[agents-command.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/agents-command.md). Delivers
the `winter agents` bullet of `product:projection-drift` and the inspection bullet of `product:agent-discovery`, which
`installed_name` beside `agent` shows.

## Change

- The `agents` command node, after `matrix::build`, takes each entry's state from
  `OnDisk { files, root: matrix.root }.status(entry.prefix, native)` when the entry has a `NativeAgent`, and none
  otherwise; no resolution is made beyond the entry's own.
- With `--json`, each `agents` entry gains `"on_disk"`: `"in_sync"`, `"stale"`, `"missing"`, or `null` when it carries
  an `error`.
- In the human table, an agent cell gains `[stale]` or `[missing]`, in yellow, two spaces after its effort, when its
  state is either; an in-sync cell is unchanged.
- The `agents` topic describes the state and its markers.

## Acceptance

- Component tests of `winter agents --json` over a fixture workspace with an extension `kit` holding agent `rev`: before
  `ws init`, each `rev` entry's `on_disk` is `"missing"`; with copies written by `serialize`, `"in_sync"`; with the
  Codex copy edited, that entry `"stale"` and the others `"in_sync"`; an entry with an `error` has `on_disk` null.
- A component test of the human table: the Codex cell of the edited case ends with two spaces and `[stale]` and the
  Claude cell has no marker.
- A component test: the command changes no file in the workspace.
- `cargo dev gate slice` exits 0.

## Out of scope

- The rest of the document and the table: `epic:agent-ready-operation/agent-model-resolution`.
