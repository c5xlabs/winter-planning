---
name: graph-module
external: github:paul-gross/winter#703
depends-on:
  - epic:agent-ready-operation/extension-declarations
---

# Build the module graph from the extension set

Adds `crates/core/src/graph.rs` with `ModuleNode`, `Graph`, `build`, `inspect`, and `Graph::adjacency` as
[spec.md](../spec.md), Domain, gives them. Delivers `engineering:shared-graph` (the one function and its skipped list),
`engineering:graph-read-authority`, and the membership and `requires` bullets of `product:declared-module-dependencies`,
over the extension set and manifest load of `epic:agent-ready-operation/extension-declarations`. A manifest that
`load_manifest` refuses is skipped under `decision:agent-ready-operation/extension-declarations/manifest-policy` and
`decision:agent-ready-operation/dependency-graph/incomplete-inputs`. Nothing calls the module until the `graph` command
and `epic:agent-ready-operation/context-quality` do.

## Change

- `build` walks `set.extensions` in order, takes each extension `adopts` answers for `Contribution::Requires`, and loads
  its manifest with `load_manifest(files, e, e.manifest)`: a load that succeeds is a node with its `requires` as
  declared, a load that fails is an entry of `skipped` with the extension's name and its `ManifestError`. Nodes are
  sorted by name, bytewise. It reads files only and writes no record; typed over `ReadFiles` alone, it can take no lock
  and write no file (`engineering:graph-read-authority`).
- `inspect` loads the configuration, resolves the extension set, calls `build`, and writes one WARNING record per
  skipped entry, origin `graph`, `only_when_switched` false, as Interfaces gives the text; a configuration that cannot
  be loaded is its `ConfigError`, before any record.
- `Graph::adjacency` answers the `{name: requires}` map, borrowing the graph.
- `context/architecture/structure.md` gains the `graph` row of spec.md, Interfaces.
- `lib.rs` re-exports `ModuleNode`, `Graph`, `build_graph`, and `inspect_graph` as spec.md, Domain, names them, for the
  component tests, as `context/architecture/structure.md`, Modules, has it for the `checks` re-exports no command
  reached yet.

## Acceptance

- A component test over a fixture workspace with standalones `b` (`requires = ["a", "zz"]`) and `a` (no `requires`),
  each holding a `winter-ext.toml`, a project with no `winter-ext.toml`, and a standalone declared with
  `extension = false`: `build` answers nodes `a` then `b`, `b`'s `requires` `["a", "zz"]`, no node for the other two,
  and `skipped` empty, under each of `adopt_extensions = "none"`, `"winter"`, and `"all"`.
- A component test: a manifest with `hooks = 1` and one declaring `[provides]` are each an entry of `skipped` with the
  extension's name and its `ManifestError`, in set order, and every other module is still a node.
- A component test of `inspect`: each skipped entry gives one WARNING line on stderr naming the module and the cause,
  with the log threshold at its default and with `-v`'s switched format; a configuration that does not parse answers its
  `ConfigError` and writes nothing.
- A component test: the same two standalones declared in `config.toml` in either order give the same nodes in the same
  order.
- A component test: no file of the fixture changes across the runs above.
- `context/architecture/structure.md` holds the `graph` row (`grep`), and the architecture tests
  (`workspace:architecture`) pass with `graph.rs` in place.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The `graph` command and its topic: `graph-command`.
- The dependency check that reads `adjacency`: `epic:agent-ready-operation/context-quality`.
