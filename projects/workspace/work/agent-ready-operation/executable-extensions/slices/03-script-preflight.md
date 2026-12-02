---
name: script-preflight
external: github:paul-gross/winter#606
depends-on:
  - epic:parallel-workspaces/component-runtime
code:
  - winter-workspace/crates/core/src/files.rs::ReadFiles
  - winter-workspace/crates/core/src/files.rs::OsFiles
---

# Refuse a declared script before it starts

Adds `crates/core/src/scripts.rs` with the preflight of [invocation-contract.md](../spec/invocation-contract.md), Script
preflight. The hook dispatch and the probe and lint runners call it to decide whether a declared script runs. Delivers
the trust line of Execution policy and the first acceptance bullet of `engineering:invocation-authority`: escaping or
symlink-redirected paths are refused before launch. Serves the refusal case of `product:controlled-execution`. Nothing
calls the preflight yet.

## Change

- `scripts.rs` takes the declaring directory and the declared value and runs the four checks in the spec's order. The
  value is joined to the directory, or replaces it when absolute, and resolved through `ReadFiles::resolve`. The
  resolved path must lie inside the declaring directory, itself resolved. It must be a regular file with links followed,
  so a directory or a dangling link counts as missing. It must be executable by the invoking user. The answer is the
  resolved path, or which of the three refusals applied, with the resolved path.
- `ReadFiles` gains a test of whether a path is executable by the invoking user, `access(X_OK)`. `OsFiles` implements it
  with that call, `MemoryFiles` from a mode it records, and each test double that implements `ReadFiles` answers it as
  it answers its other reads.
- `lib.rs` declares the module, and `context/architecture/structure.md` gains its row, if `script-invocation` has not
  landed first. The row says what the module holds and that it may call the file port and the program types.

## Acceptance

- Unit tests over `MemoryFiles`: `hooks/init.sh` that exists and is executable answers its resolved path. A missing
  path, a directory, and a dangling link each answer missing. A file without an execute bit answers not executable.
- Unit tests: `../outside.sh`, an absolute path outside the directory, and an in-directory link whose target lies
  outside each answer escaping, and nothing after that check runs. An in-directory link to another file inside answers
  that file's resolved path.
- A unit test: a declaring directory reached through a link still contains a script declared inside it, because both
  sides are resolved.
- A component test of `OsFiles` in an isolated tree: mode `0644` is not executable, `0755` is, and a file the user
  cannot execute while another user could (`0701` for a file the test owns) is not.
- `cargo dev gate slice` exits 0.

## Out of scope

- What a refusal becomes: a hook's repo error is `hook-dispatch`'s, and a check's `fail` result belongs to
  `probe-runners` and `lint-runners`.
