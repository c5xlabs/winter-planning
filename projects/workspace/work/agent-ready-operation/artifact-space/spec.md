# Artifact space spec

`winter space KIND`: a check of the operand, then `config_model::space_dir`
([exclude-lines.md](../../../delivered/agent-ready-operation/extension-management/spec/exclude-lines.md)) printed in
lexical form. The `[space]` layering is
[configuration-model.md](../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md),
Layering: a local `[space]` replaces the shared one whole. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/space.rs — re-exported from lib.rs; CommandError gains Space(#[from] SpaceError)
#[derive(Debug, thiserror::Error)]
pub enum SpaceError {
    // engineering:artifact-operand-check; the kind as termination::repr writes it (modules/space/command.py:58-62)
    #[error("invalid kind {} — a kind is a single name (letters, digits, '.', '_', '-'), not a path.", repr(.kind))]
    InvalidKind { kind: String },
}

#[derive(Debug)]
pub enum ResolveError { Kind(SpaceError), Config(Box<ConfigError>) }

// The domain entry: check_kind(kind), then config_load::load(files, cwd), then
// lexical(space_dir(&workspace.config.space, &workspace.root, homes, kind)). Reads the two configuration files and
// homes; writes nothing.
pub fn resolve(files: &dyn ReadFiles, cwd: &Path, homes: &Homes, kind: &str) -> Result<PathBuf, ResolveError>;

// [A-Za-z0-9][A-Za-z0-9._-]* over the whole operand (modules/space/command.py:43,57), a final "\n" refused:
// decision:agent-ready-operation/artifact-space/kind-line-break.
fn check_kind(kind: &str) -> Result<(), SpaceError>;

// engineering:artifact-lexical-path, decision:agent-ready-operation/artifact-space/path-normalization:
// path.components().collect(), the expression of workspace_files::location. A leading "//" becomes "/", where
// pathlib keeps it, under decision:functional-parity.
fn lexical(path: &Path) -> PathBuf;

// Shared edit, crates/core/src/config_model/space.rs::expand: the tail after "~" or "~user" drops its leading "/"s
// before the join, so "~//x" is <home>/x as pathlib's expanduser gives it, not "/x". The exclude lines, which read the
// same space_dir, gain the same parity.
```

`SpaceError` is the `Termination::Command(CommandError::Space)` payload, exit 1, error_type `"Command"`, under
`context/architecture/changes.md`, An error; this overtakes the `Termination::Space` row of
[results-and-exit-codes.md](../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
`context/architecture/structure.md` gains a `space` row: it may call `config_load`, `config_model`, `process` for
`Homes`, the error types of `termination` and its `repr`, and the file port it is handed.

## Interfaces

```text
# crates/core/src/commands/space.rs — product:artifact-destination, product:artifact-kind-safety
# reference: modules/space/command.py:46-67
winter space KIND
  call          space::resolve(cx.files, cx.cwd, cx.homes, KIND)
  Kind          Termination::Command(CommandError::Space), exit 1, stdout empty;
                checked before any workspace is located, so it holds outside a workspace and with a configuration that
                cannot be loaded (cli.py:323-345)
  Config        Termination::Config, exit 1, stdout empty
  Ok(path)      output::bytes(out, <the path's bytes (OsStrExt::as_bytes)> + "\n"), one write; exit 0
writes          stdout only; no file, no directory, no child process, no lock
                (engineering:artifact-resolution-purity, product:artifact-materialization-ownership)
topic           crates/core/topics/space.md, referenced from root.md: KIND's form, [space] root and kinds, the local
                file's whole replacement, "~", the lexical form, and that nothing is created
```

`product:artifact-location-overrides`:

| Input                                                          | stdout                          |
| -------------------------------------------------------------- | ------------------------------- |
| no `[space]`, `winter space scores`                            | `<workspace>/.winter/scores`    |
| `root = "out"`, `kinds.scores = "s"`                           | `<workspace>/out/s`             |
| shared `kinds.scores = "s"`, local `[space] root = "l"`        | `<workspace>/l/scores`          |
| `root = "~/art"`                                               | `<own home>/art/scores`         |
| `kinds.scores = "/abs/s"`                                      | `/abs/s`                        |
| `kinds.scores = "./a//b/"`                                     | `<workspace>/.winter/a/b`       |
| `kinds.scores = "~//x"`                                        | `<own home>/x`                  |
| `kinds.scores = "../out"`                                      | `<workspace>/.winter/../out`    |
| `kinds.scores = "~nobody/x"`, `nobody` unknown (exclude-lines) | `<workspace>/.winter/~nobody/x` |
| `winter space ../x`, `.x`, `a/b`, `''`, `$'a\n'`, `é`          | nothing; `SpaceError`, exit 1   |
