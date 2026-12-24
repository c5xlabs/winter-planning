---
name: workspace-conform
external: github:c5xlabs/winter-workspace#917
depends-on:
  - conformance-check
  - workspace-help
code:
  - winter-workspace/crates/core/src/termination.rs::ParseFault
  - winter-workspace/crates/core/src/commands/provision/clean.rs::args
  - winter-workspace/crates/core/src/commands/env/destroy.rs::args
  - winter-workspace/crates/core/src/commands/prune.rs::args
---

# Hold the workspace CLI to the style

Repository: `c5xlabs/winter-workspace`. Workspace is the model for the style and still departs from it: a typo gets no
suggestion, `--force` only answers the prompt on some commands and also overrides refusals on others, and
`provision clean` has a spelling of its own for the same thing. Close those gaps without breaking a call and run
[the check](../spec.md#the-check). Delivers Workspace's part of `product:recover-from-a-mistake`,
`product:use-the-command`, and `product:guides-out-of-the-way`.

## Change

- An unknown command, option, or guide gets a `tip:` line with up to three close names.
- `env clean`, `env destroy`, `prune`, `reset`, and `provision clean` accept `--yes`, which answers the prompt and
  overrides no refusal. `--force` keeps its present effect on each. `--confirm-clean` keeps working and leaves help.
- `--json` where a command would ask accepts `--yes` as it accepts `--force`.
- `checkout`, `env clean`, `env destroy`, `reset`, `restack`, and each command `wctx:cli-examples` covers show an
  example, with the dry run first where there is one.
- Add the `variables` guide, which names every variable and links to `tracing` and `logging`.
- The gate runs the check on the built binary, fetched at a pinned commit and digest. It skips the bare-command and
  unknown-guide exit codes until `decision:cli-style/bare-command` is made.

## Acceptance

- The check passes with only those two assertions skipped (`workspace:full-gate`).
- `env destroy --yes` on an environment with uncommitted work is refused as an unforced one is, and `--force` still
  removes it (`workspace:component-test`).
- Every command line in the recorded scenarios gives the same exit code and effects as before (`workspace:scenario`).
- The change carries a note (`workspace:notes`).
