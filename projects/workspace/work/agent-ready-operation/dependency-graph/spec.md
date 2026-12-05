# Dependency graph spec

`winter graph [--json]` and the graph `winter lint`'s dependency check reads. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/graph.rs — engineering:shared-graph, engineering:graph-read-authority
// lib.rs re-exports ModuleNode, Graph, build as build_graph, and inspect as inspect_graph
pub struct ModuleNode { pub name: String, pub requires: Vec<String> }   // the extension's name; requires as declared
pub struct Graph {
    pub nodes: Vec<ModuleNode>,                       // sorted by name, bytewise
    pub skipped: Vec<(String, ManifestError)>,        // left out: the extension's name and its load failure, set order
}

// For each extension e of set.extensions, in set order, with
// adopts(workspace.config.adopt_extensions, e, Contribution::Requires), which answers e.manifest under every mode:
// extensions::load_manifest(files, e, e.manifest); Ok -> a node, Err -> skipped. Reads files only; writes no record.
// Names are unique: resolve gives one Extension per declared repository. A manifest the reference reads but
// load_manifest refuses ([provides], a bad skills_dir, hooks not a table) is skipped, under
// decision:agent-ready-operation/extension-declarations/manifest-policy.
// reference: modules/graph/graph_service.py:36-48
pub fn build(files: &dyn ReadFiles, workspace: &Workspace, set: &ExtensionSet) -> Graph;

// The command's domain entry: config_load::load(files, cwd), extensions::resolve(files, &workspace), build, then one
// record per skipped entry (Interfaces). Err is the load's ConfigError, before any record.
pub fn inspect(files: &dyn ReadFiles, cwd: &Path, diagnostics: &mut Diagnostics<'_>) -> Result<Graph, ConfigError>;

// The adjacency map lint reads: {name: requires}. Equal to what `--json` prints. It borrows the Graph, so a caller
// binds the Graph first and keeps it alive while the map is read.
impl Graph { pub fn adjacency(&self) -> BTreeMap<&str, &[String]>; }
```

Sources: [extension-set.md](../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md)
(`Extension`, `ExtensionSet`, `adopts`, `Contribution::Requires`) and
[extension-manifest.md](../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md)
(`load_manifest`, `ManifestError`).

## Interfaces

```text
# crates/core/src/commands/graph.rs — product:declared-module-dependencies, product:dependency-query-consumption,
# product:dependency-evidence-completeness
# reference: modules/graph/command.py, handler.py, graph_reporter.py
winter graph [--json]
  call              graph::inspect(cx.files, cx.cwd, diagnostics); Err -> Termination::Config, exit 1, stdout empty
  skipped           written by inspect: one WARNING record per entry, in order, origin "graph",
                    only_when_switched false (decision:parallel-workspaces/component-runtime/unswitched-log-records):
                    "skipping <name> in dependency graph — <ManifestError>"    (graph_service.py:45)
  text              no node      -> output::line "no modules with a winter-ext.toml found"
                    else output::text, per node "<name> → <requires joined by ", ">\n", or "<name> → —\n" when
                    requires is empty
  --json            output::document of a serde_json::Value::Object built from graph.adjacency(), each value an
                    Array of Strings: one line, keys sorted; no node -> {}
                    (decision:parallel-workspaces/component-runtime/json-encoding)
  exit              0 whenever configuration loaded; a stdout that cannot be written is
                    decision:parallel-workspaces/component-runtime/unwritable-stdout
```

```text
topic             crates/core/topics/graph.md, referenced from root.md: what a module is, the "→"/"—" listing, the
                  --json map, that a skipped module draws a warning, and that adopt_extensions does not change the graph
architecture      context/architecture/structure.md gains a graph row: it may call config_load, config_model,
                  extensions, diagnostics, logging, the error types of termination, and the file port it is handed; the
                  command file names none of them
```

| Workspace                                              | `winter graph`                            | `--json`                      |
| ------------------------------------------------------ | ----------------------------------------- | ----------------------------- |
| no extension with a manifest                           | `no modules with a winter-ext.toml found` | `{}`                          |
| `b` requires `["a", "zz"]`, `a` requires none          | `a → —` / `b → a, zz`                     | `{"a":[],"b":["a","zz"]}`     |
| `c`'s manifest has `hooks = 1` (manifest-policy)       | `c` absent; warning on stderr             | `c` absent; warning on stderr |
| `e`'s manifest declares `[provides]` (manifest-policy) | `e` absent; warning on stderr             | `e` absent; warning on stderr |
| `d` declared with `extension = false`                  | `d` absent, no warning                    | `d` absent                    |
| a project repository with no `winter-ext.toml`         | absent                                    | absent                        |
