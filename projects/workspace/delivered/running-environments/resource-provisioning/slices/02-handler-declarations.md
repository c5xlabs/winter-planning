---
name: handler-declarations
external: github:paul-gross/winter#433
depends-on:
  - module-scaffold
---

# Parsing the `[provision]` table into handlers

Adds the parse of [provision-declarations.md](../spec/provision-declarations.md), Data: the loaded configuration's raw
`[provision]` table read into `Handler`s of [commands.md](../spec/commands.md), Domain, in stage then declaration order,
with the closed key set, the check order, and the first fault reported as `ConfigError::ProvisionEntry`. Handlers come
from the workspace configuration alone; the reference also collects every adopted extension's `[provision]`, a
registered deviation under `decision:workspace-provision-handlers` and `decision:rough-parity`. Delivers the declaration
bullet of `product:ordered-preparation`, the undeclared-project bullet of `product:targeted-resource-actions`, and the
dependency-stage bullet of `product:required-service-preconditions`, since `required_services` is refused outside
`resource` and `data`.

## Change

- `provision.rs` gains the parse over `Workspace.config.provision` and the declared project repositories, answering
  `Vec<Handler>` or the first `ProvisionEntryError`, in the check order of provision-declarations.md, Data.
- A command field is a non-empty string, taken as one command, or a non-empty array of non-empty strings; a parsed
  `Handler` never holds an empty command list.
- `project` is accepted only with `scope = "feature-environment"` and only as the explicit `name` of a declared project
  repository; `ProjectUnknown.declared` lists only explicit names.
- `name` is unique within its scope across all three sub-targets.
- No extension manifest is read. Nothing calls the parse until `provision-commands`, so the parse, `parse_handlers`, is
  `pub` and re-exported by name from `lib.rs` for its tests, as destroy.md's Visibility paragraph gives for its entries
  ([destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Domain); `Handler` and
  the error types it names are already re-exported by `module-scaffold`.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests, one per fault, each the first fault of its entry in the spec's check order: an unknown sub-target, a value
  that is not an array, an entry that is not a table, unknown keys, a missing and an invalid `scope`, each
  `CommandFault` of `apply` and of a present `destroy`, `reset`, and `clean`, `required_services` under `dependency` and
  as a non-string array, `project` with another scope, as a non-string, and naming an undeclared project, a non-string
  `name`, and a duplicated `name`.
- A unit test: an entry with both unknown keys and a missing `apply` answers `UnknownKeys`.
- Unit tests: `apply = "make"` and `apply = ["a", "b"]` parse to one and two commands; handlers come out in
  `dependency`, `resource`, `data` order, each stage in declaration order, with `index` counted from 0.
- Unit tests: `name = "db"` in a workspace-scope and a feature-environment-scope entry both parse; the same `name` twice
  in one scope, across `resource` and `data`, is `NameDuplicate`.
- A unit test: a project declared by `url` alone is not a valid `project`, and `ProjectUnknown.declared` omits it.
- An absent `[provision]` parses to no handler.
- `cargo dev gate slice` exits 0.
