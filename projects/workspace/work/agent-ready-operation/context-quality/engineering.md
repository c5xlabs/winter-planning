# Context quality engineering requirements

For `epic:agent-ready-operation/context-quality`.

## What already holds

Configuration parses `[core_checks.file_size]` and the workspace's `lint` scripts; `checks::parse_lint_output` reads a
lint program's findings; and service-orchestration's `services::active` and `declared_index` read the active providers'
declared services, which `service catalog` merges into scope-qualified names. This epic resolves scopes, builds the
three built-in checks, applies exemptions, and reports.

## Brief requirements

- engineering:quality-read-authority — Lint takes no workspace lock and writes no file; its only child processes are
  `git` read-only commands and the lint programs. Serves `product:quality-check-catalog`.

## Built-in checks are first-party code (engineering:quality-builtin-checks)

The three built-in checks run in the binary's own process, with no bundled script, interpreter, or second `winter`
invocation, under `decision:rust-replacement`; the dependency check takes the graph from dependency-graph's function
rather than a `graph --json` call. Serves `product:quality-check-catalog`.

Acceptance:

- A test over the reference tool's `tools/winter-lint/test_extractability.py` cases gives the same findings.

## Fail-safe exemption matching (engineering:quality-exemption-safety)

Pattern compilation is total: any declared text compiles to a matcher or to a warning, never to an error that ends the
run, and a rule that cannot be used suppresses nothing. The stale-rule walk records a symbolic link to a directory
without descending it, so it terminates on any tree. Serves `product:quality-scoped-exemptions` and
`product:quality-exemption-accountability`.

Acceptance:

- A property test over arbitrary pattern text shows compilation never fails.
- A stale-rule walk over a tree with a symlink cycle terminates.
