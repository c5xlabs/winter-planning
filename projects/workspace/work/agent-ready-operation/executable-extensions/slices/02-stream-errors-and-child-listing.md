---
name: stream-errors-and-child-listing
external: github:paul-gross/winter#605
depends-on:
  - epic:parallel-workspaces/repository-catalog
code:
  - winter-workspace/crates/core/src/programs.rs::RunPrograms
  - winter-workspace/crates/core/src/programs.rs::OsPrograms::children_of
  - winter-workspace/crates/core/src/bootstrap/checkout.rs::commands
  - winter-workspace/crates/core/src/nested.rs::Nesting::run
---

# Tell a failed start from a failed read, and list children portably

Changes the delivered program port as [invocation-contract.md](../spec/invocation-contract.md), Execution policy,
process tree, gives it: `stream` says whether its child could not be started or failed after the start, and
`children_of` lists with a `ps` form that Linux and macOS both accept. A change to a delivered port whose other callers
keep their behaviour. Serves the launch-failure half of `product:controlled-execution` and the process-tree cleanup of
`engineering:invocation-authority`, under `decision:agent-ready-operation/execution-policy`. Hook dispatch reads the two
errors as `HookError::Spawn` and `HookError::Read`. That mapping is `hook-dispatch`'s.

## Change

- `RunPrograms::stream` returns `Result<Exit, StreamError>`. `StreamError::Start(io::Error)` is an error before a child
  exists, including the refusals of a call that `stream` does not take and the default body's `Unsupported`.
  `StreamError::Read(io::Error)` is an error after the spawn. On a read failure `OsPrograms` still kills the child and
  its direct children and reaps the child, as it does today.
- Every existing caller of `stream` keeps reporting the `io::Error` it reports today: the repository setup commands of
  `bootstrap/checkout.rs`, the nested invocation of `nested.rs`, and the forwarding `stream` of `git.rs`. Each test
  double that implements `stream` moves to the new signature.
- `OsPrograms::children_of` runs `ps -A -o pid= -o ppid=` and keeps the pids whose parent is the child's pid, instead of
  `ps --ppid`. Its fallbacks stay: a missing `ps` or a failed listing answers no children. `kill_tree`'s comment names
  the new form. With this change the git-timeout kill of standalone pins also works on macOS.
- `lib.rs` re-exports `StreamError` with the program port, since the component tests' doubles implement `stream`.
- Files touched: `crates/core/src/programs.rs`, `crates/core/src/lib.rs`, the `stream` callers and test doubles in
  `crates/core/src/`, and `crates/core/tests/{programs,checkout,env_destroy_nested}.rs`.

## Acceptance

- A component test: `stream` of `Program::Argv` naming a file that does not exist returns `StreamError::Start`, delivers
  no line, and starts nothing.
- A component test: a `stream` call with `Group::Own` returns `StreamError::Start` of kind `InvalidInput`, and nothing
  starts.
- A unit test of the listing parse: from `"  12     1\n  13    12\n  14    13\n  15    12\n"` the children of 12 are 13
  and 15. Blank or malformed lines are skipped.
- A component test: a `Group::Inherit` call that outlives its timeout, whose shell has started a sleeping child, leaves
  neither process alive. The existing timeout and kill tests of `crates/core/tests/programs.rs` pass unchanged.
- The setup-command tests of `ws init` pass unchanged, including a `cmd` whose program cannot be started.
- `cargo dev gate slice` exits 0.

## Out of scope

- Mapping the two errors to a hook's repo error: `hook-dispatch`.
