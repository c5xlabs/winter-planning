# Dependency graph engineering requirements

For `epic:agent-ready-operation/dependency-graph`.

## What already holds

`epic:agent-ready-operation/extension-declarations` resolves the extension set and loads each manifest, its `requires`
included, with typed load failures; the delivered command surface and output formats fix `winter graph [--json]`, its
stdout, and exit 0. This epic adds the graph built from those and its two renderings.

## Brief requirements

- engineering:graph-read-authority — Building the graph reads configuration, manifests, and checkout path facts only: it
  runs no extension program, takes no lock, and writes nothing. Serves `product:declared-module-dependencies`.

## One graph for every consumer (engineering:shared-graph)

The command and `winter lint`'s dependency check obtain the graph from one function over the same extension set and
manifest load, so they cannot disagree about which modules exist or what they declare. The function returns the left-out
modules and their load failures alongside the nodes, so each caller decides how to report them. Serves
`product:dependency-query-consumption` and `product:dependency-evidence-completeness`.

Acceptance:

- A test over one fixture workspace shows the command's `--json` object and the graph lint reads are equal.
- The order of nodes and of `requires` does not depend on directory enumeration order.
