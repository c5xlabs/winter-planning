---
name: extractability
external: github:paul-gross/winter#719
depends-on:
  - lint-scopes
code:
  - winter-workspace/crates/core/src/checks.rs::lines
  - winter-workspace/crates/dev/src/architecture.rs::COMMAND_FILE_NAMES
---

# The `extractability` check reports undeclared references, layering breaks, and `requires` cycles

Adds `crates/core/src/lint/builtin.rs` with `CORE`, `PRUNE`, the Markdown walk, and `extractability`, as
[builtin-checks.md](../spec/builtin-checks.md), Domain, gives them, and builds its Markdown walk and extractability
sections. Delivers the `extractability` bullet of `product:quality-check-catalog` and the reference-suite acceptance of
`engineering:quality-builtin-checks`: the check runs in process over the adjacency map it is handed, with no bundled
script, interpreter, or second `winter`. Under `decision:agent-ready-operation/context-quality/builtin-checks`;
`requires` is read from the checkout being checked, under
`decision:agent-ready-operation/context-quality/check-source-precedence`. A manifest that is not UTF-8 is a `fail` of
this check rather than the reference's traceback, a registered deviation of `decision:reference-crashes`. Builds on the
`lint` module of `lint-scopes`. The map comes from `epic:agent-ready-operation/dependency-graph` once `lint-run` binds
it; until then nothing outside the tests calls the check.

## Change

- `lint.rs` declares `pub(crate) mod builtin;`. `builtin.rs` holds `CORE`, `PRUNE`, and the walk: Markdown files first,
  links followed, then subdirectories not in `PRUNE` and not symbolic links; a directory that cannot be listed adds
  nothing.
- `extractability` collects the files of its paths, an explicit `.md` path once and each directory walked, with no
  gitignore filter. Per file it finds the owner and its `requires` from the nearest `winter-ext.toml`, skips fenced
  lines and every line of a block holding the example marker, and judges each `REF` and `IMPORT` target by the verdict
  table, one `fail` per finding with the file and line. An import that stays inside the owner is dropped. After the
  files it reports one `fail` per `requires` cycle of the map, with no file or line.
- A manifest is read once per path; an absent, unreadable, or unparseable one is an empty table; one that is not UTF-8
  is also one `fail` with no file or line, after the findings of the file that first read it.
- `checks::lines` becomes `pub(crate)`.
- `COMMAND_FILE_NAMES` gains `"lint::builtin"`, its exact-list unit test one name longer; the `lint.rs` row of
  `context/architecture/structure.md` gains the `builtin` child. `context/architecture/structure.md` gains a
  `lint/builtin.rs` row naming what this slice lands, toward the row of [lint.md](../spec/lint.md), Domain, and its
  `fancy-regex` row gains the `REF`, `IMPORT`, and `MARKER` patterns.
- `lib.rs` re-exports `CORE` and `extractability` by name for the component tests, as `lint-scopes` does.

## Acceptance

- Unit tests (`workspace:unit-test`) of each verdict row with its message and remediation: a module's own target, core
  to core, and an extension to a core module give nothing; `workspace` to `winter-c` gives
  ``core module `workspace` references extension `winter-c` (layering violation)``; a declared target gives nothing,
  known or not; a known undeclared one gives
  `` `winter-a` references `winter-c` but does not declare it in `requires` ``; any other gives
  `` `winter-a` references unknown / uninstalled module `winter-z` ``.
- Unit tests of the patterns: `REF` keeps `winter-c` from `` `winter-c:/x` `` and drops `http://` and `foo:/x`, and
  finds nothing after `a.` or `x-`; `IMPORT` trims trailing `.,;:!?)]}>"'` and drops a target with no `/` or `.`;
  `MARKER` matches `<!--winter-lint:EXAMPLE-->` and `<!--  winter-lint:  example  -->`.
- Unit tests of the cycles: the map `{winter-a: [winter-b], winter-b: [winter-a], winter-c: [winter-c, winter-q]}` gives
  two findings, ``dependency cycle in `requires`: winter-a → winter-b → winter-a`` then
  ``dependency cycle in `requires`: winter-c → winter-c``, each with the remediation
  `Break the cycle — a module's requires graph must be acyclic.`; a map with no cycle gives none.
- The cases of the reference tool's `tools/winter-lint/test_extractability.py` at `b57b020` are ported: its verdict,
  pattern, and cycle cases as unit tests, and its `check_paths` cases as component tests (`workspace:component-test`)
  over fixture trees, each giving the findings that case asserts.
- A component test over a tree with `mod-a/winter-ext.toml` naming `winter-a` and requiring `winter-b`,
  `mod-c/winter-ext.toml` naming `winter-c` beside `mod-c/a.md`, the map keys `winter-a`, `winter-b`, and `winter-c`,
  and `mod-a/guide.md` holding, by line: `winter-b:/x.md`; `winter-c:/y.md`; `winter-z:/q.md`; a fence around
  `winter-c:/f.md`; a block, set off by a blank line on each side, of `<!-- winter-lint:example -->` and
  `winter-c:/e.md`; `@../mod-c/a.md`; `@./local.md`; `winter:/w.md`. It gives three findings, at lines 2, 3, and the
  `@../mod-c/a.md` line, each source `core`, check `extractability`, status `fail`, file `mod-a/guide.md`. A root
  `notes.md` holding `winter-c:/z.md` adds the layering finding of owner `workspace`.
- A component test: a `.md` file under `node_modules/`, one under a linked directory, and a non-`.md` file are not read;
  a gitignored `.md` file is checked; a path given both as a file and inside a walked directory is checked once.
- A component test: a `winter-ext.toml` that is not UTF-8 gives one `fail` with check `extractability` and no file or
  line, after the findings of the first file it owns; that module is named for its directory and declares nothing.
- The architecture tests (`workspace:architecture`) pass with the `lint::builtin` name and row.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Building the graph and handing its adjacency map to the check: `lint-run`.
- `file-size` and `required-services`: `file-size` and `required-services`.
