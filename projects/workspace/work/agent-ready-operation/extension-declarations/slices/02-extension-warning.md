---
name: extension-warning
external: github:paul-gross/winter#565
depends-on:
  - epic:parallel-workspaces/workspace-bootstrap
code:
  - winter-workspace/crates/core/src/bootstrap.rs::Action
  - winter-workspace/crates/core/src/bootstrap.rs::text
---

# Declare the `extension_warning` report event

Adds `Action::ExtensionWarning`, the event of [extension-set.md](../spec/extension-set.md), Shared report event. It is
declared here, upstream of its two emitters: the context file step of `epic:agent-ready-operation/extension-management`
and the skill pass of `epic:agent-ready-operation/harness-projection`, which build in parallel. The row's wording is the
binary's own under `decision:functional-parity`. Nothing in this epic emits it.

## Change

- `Action` gains `ExtensionWarning`, wire name `extension_warning`. Its `RepoAction` carries `repo` the extension's
  name, `location` its source, and `detail` the warning.
- `bootstrap::text` writes it on stderr as `[<repo>] extension warning: <detail>`, one line per event; `document` writes
  it as every other `repo_action`, with `action` `extension_warning`.
- No step emits it yet, and no existing row or wire name changes.

## Acceptance

- `action_wire_names_are_stable` pairs `ExtensionWarning` with `extension_warning`.
- `actions_keep_all_fields_and_their_wire_names` holds the variant: its JSON is
  `{"type": "repo_action", "repo", "location", "action": "extension_warning", "detail"}`.
- `every_action_has_its_row_on_its_stream` holds the variant on stderr: for repo `api` and detail `d`, `text` answers
  the line `[api] extension warning: d`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Emitting it: `epic:agent-ready-operation/extension-management` and `epic:agent-ready-operation/harness-projection`.
