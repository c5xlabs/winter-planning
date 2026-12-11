# Scopes

How `winter lint`'s arguments become the ordered scopes of one run, and the `--changed` file set. The bare-name shape of
SCOPES and `WINTER_INVOCATION_CWD` are
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md)'s (Combination
rules, Process inputs); `LintScope` and `LintScopeKind` are
[invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md)'s,
Check results; the run that consumes the scopes is [lint.md](./lint.md). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/lint/scopes.rs — product:quality-content-scope, product:quality-changed-content
pub struct Request { pub names: Vec<String>, pub all: bool, pub changed: bool }
pub struct Resolved { pub scope: LintScope, pub label: String }   // label: the human header, `started.label`
pub enum Resolution { Scopes(Vec<Resolved>), NoMatch }           // NoMatch: every name a glob, none matched

// decision:agent-ready-operation/context-quality/cwd-default
// WINTER_INVOCATION_CWD of the snapshot when set and non-empty, as given; else `cwd` (modules/lint/command.py:76).
// A relative value is joined to `cwd` wherever a path is resolved, and kept as given in `git -C` and NotInRepository.
pub fn invocation_cwd(env: &ProcessEnv, cwd: &Path) -> PathBuf;

// Runs first in lint.md, Run, before the shape check: the reference sets the attribute while parsing
// (modules/lint/command.py:16). Sets at most one trace attribute through ports.tracer; reads only; never fails.
pub fn report_env(ports: &Ports<'_>, diagnostics: &mut Diagnostics<'_>, cwd: &Path, names: &[String]);

// Runs after the shape check and the load of lint.md, Run. Lists the environments itself, once, and only on a
// branch that reads them. Writes no file; its only child processes are the git reads of --changed.
pub fn resolve(ports: &Ports<'_>, diagnostics: &mut Diagnostics<'_>, workspace: &Workspace, cwd: &Path,
    invocation: &Path, request: &Request) -> Result<Resolution, LintError>;   // LintError: lint.md, Domain

// crates/core/src/termination.rs — the LintScopeError of results-and-exit-codes.md's CommandError::Lint; exit 1
#[derive(Debug, thiserror::Error)]
pub enum LintScopeError {
    #[error("{} are mutually exclusive", .given.join(", "))]
    Exclusive { given: Vec<&'static str> },  // two or more of "a scope name", "--all", "--changed", in that order
    #[error("`{name}` matches both a repo and an env — rename one to disambiguate")]
    Ambiguous { name: String },
    #[error("unknown scope `{name}` — expected a project-repo name, an env name, --all, or --changed")]
    Unknown { name: String },                // a standalone repository's name, and the workspace's, included
    #[error("--changed must run inside a git repository (cwd: {})", .cwd.display())]
    NotInRepository { cwd: PathBuf },        // the invocation directory as given
}
```

## Interfaces

### Resolution

```text
# reference: modules/lint/scope_resolver.py:88-203; modules/workspace/pattern_match.py:9-68
exclusive    given := "a scope name" when names, "--all" when all, "--changed" when changed; two or more ->
             LintScopeError::Exclusive, before resolve lists the environments or runs git
branch       changed -> --changed (below); names -> Names; all -> All; none -> Default
envs         environments::present(files, root, &config, &state_registry::read_in_order(files, root)?), by index;
             a ConfigError -> LintError::Config; an InternalError -> LintError::Internal
             registered deviation, decision:reference-crashes: a candidate directory that cannot be listed ends the
             reference with a traceback (modules/workspace/internal/read_workspace_repository.py:87); here it is the
             internal failure `present` answers, exit 1
projects     config.project_repositories in order (shared file, then local), each by common.name
worktree     worktree(E, p) := location(root, E/p), present or not
```

| Branch                                     | Kind      | Label                             | Paths                                                       |
| ------------------------------------------ | --------- | --------------------------------- | ----------------------------------------------------------- |
| Default, invocation directory inside env E | `Env`     | `env: E`                          | worktree(E, p) per project                                  |
| Default otherwise, and `--all`             | `All`     | `all envs`                        | per env E of `envs` in order, per project p: worktree(E, p) |
| Name N of a project                        | `Repo`    | `repo: N`                         | `location(root, PROJECTS_DIR/N)`, the source checkout       |
| Name N of an env                           | `Env`     | `env: N`                          | worktree(N, p) per project                                  |
| `--changed`, repository top T              | `Changed` | `changed (<T's final component>)` | Changed set, below                                          |

```text
default      i := files.resolve(invocation joined to cwd); r := files.resolve(root); i not under r, or i == r ->
             All; the first component of i under r is in envs -> Env of it; else All     (scope_resolver.py:118-141)
names        literal := the names for which pattern_match::is_glob is false, de-duplicated, sorted bytewise
             globbed := only when some name is a glob: the set of project names and envs, minus literal, each kept when
                        pattern_match::fnmatchcase(name, g) holds for some given name g, sorted bytewise
             resolved := literal, then globbed; empty -> Resolution::NoMatch, reachable only when every name is a glob
             per resolved name, in order, all before any scope runs, so a refusal leaves stdout empty:
               a project and an env -> Ambiguous; a project -> Repo; an env -> Env; neither -> Unknown
             a repository that is both project and standalone resolves as the project (scope_resolver.py:177-183)
```

### Trace attribute

```text
# report_env; reference: modules/workspace/env_target.py:72-99,123-135, discovered_only
segments     each name's part before its first "/", "" and "workspace" dropped; none -> nothing, nothing read
envs         config_load::load(files, cwd), then `envs` of Resolution on its workspace; any Err -> the Debug record
             "could not report the command's target env: <cause>" (env_target.py:84,135), whether or not tracing
             is on (decision:functional-parity), and nothing else
set          the envs for which fnmatchcase holds against some segment; exactly one ->
             ports.tracer.set_command_attribute("winter.env", it); else nothing
             # the reference lists envs only with tracing on; here they are listed either way, which reads only
```

### Changed set

```text
# product:quality-changed-content, decision:agent-ready-operation/context-quality/changed-evidence
# reference: modules/lint/scope_resolver.py:23-47,207-264
every call   git::run(ports.programs, cwd, ["-C", <dir>, …]), `status` alone with --no-optional-locks first; stdout read as UTF-8 with U+FFFD for invalid bytes;
             Err (git not started) or a non-zero exit is "no answer"; a non-zero exit writes nothing; an Err writes
             one Debug record (lint.md, Domain): "git <the arguments after <dir>, joined by " "> failed in <dir>:
             <the InternalError's text>"                                                               (scope_resolver.py:263)
top          git -C <invocation, as given> rev-parse --show-toplevel; T := stdout trimmed (checks::strip)
             no answer, or T empty -> LintScopeError::NotInRepository { cwd: invocation as given }
dirty        git --no-optional-locks -C T status --porcelain -z, so no index lock is taken
             (engineering:quality-read-authority); no answer -> none
             stdout split at NUL; a field of fewer than 4 characters is skipped; else its path is the field from
             character 3; when the field's first two characters hold `R` or `C`, the next field, the original path,
             is skipped. An untracked directory arrives as one entry, `dir/`, and is checked as that directory
base         git -C T rev-parse --abbrev-ref --symbolic-full-name @{u}: answered and trimmed non-empty -> it
             else git -C T rev-parse --verify --quiet origin/<config.main_branch>: answered -> that text
             # config.main_branch is the workspace's, not a project's
             else no base, silently: no unpushed paths
unpushed     git -C T diff --name-only -z <base>..HEAD; no answer -> none; NUL fields, empty ones dropped
paths        dirty, then unpushed, de-duplicated by relative text, first kept; each location(T, rel), which drops
             a trailing "/"; a deleted or renamed-away path is kept and later found to be no file
```
