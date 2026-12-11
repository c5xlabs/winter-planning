# Dependency graph requirements

For `epic:agent-ready-operation/dependency-graph`.

## Inspect declared dependencies (product:declared-module-dependencies)

An author can see every installed extension module and the modules it declares it needs, in one listing, without opening
each `winter-ext.toml`.

Acceptance:

- Each extension of the workspace's extension set whose checkout holds a `winter-ext.toml` is one module, named by its
  repository name, under every `adopt_extensions` mode; a repository that is no extension, or has no manifest, is not a
  module.
- A module's dependencies are its manifest's `requires` in declared order, including names that match no installed
  module; a module that declares none is still listed.
- `winter graph` prints one line per module, sorted by name, as `name → dep, dep`, with `—` for a module with no
  dependencies; with no module it prints `no modules with a winter-ext.toml found`.
- The command changes nothing on disk, runs no extension program, and exits 0 once the configuration loads.
- A configuration that cannot be loaded ends the command with the ordinary configuration error and nothing on stdout.

## Query the graph from a tool (product:dependency-query-consumption)

A script or agent can read the same graph as data instead of parsing the listing.

Acceptance:

- `winter graph --json` prints one line holding one JSON object that maps each module name to its ordered `requires`
  list, with keys sorted; an empty graph is `{}`.
- Unchanged manifests give byte-identical output on every run.
- `winter lint`'s dependency check sees the same modules and `requires` this command prints.

## Leave out a module that cannot be read (product:dependency-evidence-completeness)

An author whose manifest fails to load still gets the rest of the graph, as
`decision:agent-ready-operation/dependency-graph/incomplete-inputs` sets.

Acceptance:

- A module whose `winter-ext.toml` fails to load is left out of the listing and of `--json`, and the command still
  exits 0.
- A warning on stderr names the module and the load failure, at the default log level and under `-v`; stdout keeps only
  the graph.
