---
name: service-catalog-command
external: github:paul-gross/winter#428
depends-on:
  - activation
  - os-provider-host
  - service-status-command
---

# The hidden `service catalog` command

Adds `service catalog`, its row of command-surface.md and its shape B document of output-formats.md, as
[provider-contract.md](../spec/provider-contract.md), Provider results, gives it: the merged `declared` of every active
provider, `workspace/<name>` for a workspace service and `*/<name>` for an env service, workspace names first, each
group sorted. Catalog membership is read from the providers' configuration alone, never from runtime observation.
Delivers the catalog half of `product:service-declaration-continuity` and the no-provider bullet of
`product:provider-binding` for `catalog`.

## Change

- `services/commands.rs` gains `service_catalog` of provider-contract.md, Command entries, re-exported on its `lib.rs`
  line: it runs `active`, builds the index once with `ReadDeclared::Always`, and writes the document and every warning
  and diagnostic below.
- `crates/core/src/commands/service/catalog.rs` registers `catalog`, hidden, always JSON: `{"services": [...]}`. Its one
  domain call is `service_catalog`, whose `ServiceEnd` it maps as `service-status-command` does.
- The names come from one `declared_index` with `ReadDeclared::Always`, so one active provider is read too: a provider
  whose `declared` fails is left out, with the index's one warning naming it, and the exit stays 0; a name two providers
  declare is listed once with no diagnostic, as the reference merges it; `collision` is not read.
- No active provider: `{"services": [], "error": <the no-provider message>}`, exit 0. `RemovedLayout`: one diagnostic,
  exit 1, no document.
- No provider action but `declared` is called, and no process is started by the command itself.

## Acceptance

- A component test through `InProcess`: with no provider configuration, `service catalog` prints the document with an
  empty `services` and an `error` naming the three paths, exit 0; with the old tmux layout alone it exits 1 and prints
  nothing on stdout.
- Unit tests of `service_catalog` over two test implementations: docker declaring `Workspace` `db` and `cache`, tmux
  `Env` `web` and `api`, answer `workspace/cache`, `workspace/db`, `*/api`, `*/web`; tmux's `declared` failing answers
  docker's two with one warning naming tmux.
- A unit test: both declaring `Env` `api` lists `*/api` once, writes nothing on stderr, and exits 0.
- A unit test: no `up`, `down`, `status`, `restart`, or `logs` is recorded.
- `cargo dev gate slice` exits 0.
