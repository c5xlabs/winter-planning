---
name: workspace-help
external: github:c5xlabs/winter-workspace#916
code:
  - winter-workspace/crates/core/src/parse/help.rs::categorize_root
  - winter-workspace/crates/core/src/parse/help.rs::TRACING_NOTICE
  - winter-workspace/crates/core/src/parse.rs::root
---

# Bring the workspace help to the shared layout

Repository: `c5xlabs/winter-workspace`. The root help ends with a line about `WINTER_OTEL_EXPORTER_OTLP_ENDPOINT`, and
`-v` explains `WINTER_LOG_LEVEL`; `context tracing` and `context logging` already cover both. Some lines run far past
the screen and a few arguments have no description. Print the proposed [screen](../spec.md#screens) and fix the rest.
Delivers Workspace's part of `product:find-the-command` and `product:use-the-command`.

## Change

- The root prints the proposed screen: no tracing line, `Help:` last, and `help` listed.
- `-V` works beside `--version`.
- Text wraps at 100 columns, on `service up`, `merge`, `env reset`, and wherever else it runs over.
- `inspect path`, `plugin act`, and `plugin observe` describe their arguments. The summaries of `env reset`,
  `standalone freeze`, and `standalone update` fit their listing line, with the rest moved into the description.
- Notes and examples sit under `Examples:` or in the description, not loose at the end.
- `help <topic>`, for a guide that is not a command, names the `context` command that prints it.
- Exit codes, stream use, and error text stay as they are.

## Acceptance

- `--help` at the root matches the proposed screen byte for byte (`workspace:component-test`).
- No level of help has a line over 100 columns, a listing line over 80, or an argument or option without a description;
  the test walks every command (`workspace:component-test`).
- The recorded scenarios for the root and `env` change only in help text (`workspace:scenario`).
- The change carries a note (`workspace:notes`).

## Out of scope

- What a bare `winter workspace` returns, in `workspace-bare-exit`.
