---
name: lint-scopes
external: github:paul-gross/winter#717
depends-on:
  - epic:agent-ready-operation/executable-extensions
code:
  - winter-workspace/crates/core/src/checks.rs::strip
  - winter-workspace/crates/dev/src/architecture.rs::COMMAND_FILE_NAMES
---

# Resolve `winter lint`'s scopes and the `--changed` file set

Adds `crates/core/src/lint.rs` with `LintError`, its child `lint/scopes.rs` with `Request`, `Resolved`, `Resolution`,
`invocation_cwd`, `report_env`, and `resolve`, and `LintScopeError` in `termination.rs`, as
[scopes.md](../spec/scopes.md), Domain, and [lint.md](../spec/lint.md), Domain, give them. Builds scopes.md, Resolution,
Trace attribute, and Changed set. Delivers the default-scope, scope-name, and glob-match bullets of
`product:quality-content-scope` and the resolution half of its refusal bullet; the changed-set, outside-a-repository,
and missing-evidence bullets of `product:quality-changed-content`; and the status read of
`engineering:quality-read-authority`. Under `decision:agent-ready-operation/context-quality/cwd-default`,
`decision:agent-ready-operation/context-quality/changed-evidence`, and `decision:reference-crashes` for a candidate
environment directory that cannot be listed. The scope value is `LintScope` with `LintScopeKind` of
`epic:agent-ready-operation/executable-extensions`. Nothing calls `resolve` or `report_env` until `lint-run`.

## Change

- `lib.rs` gains `mod lint;`. `lint.rs` holds `LintError` as lint.md, Domain, gives it and declares
  `pub(crate) mod scopes;`.
- `resolve` refuses two or more of a scope name, `--all`, and `--changed` with `LintScopeError::Exclusive` before it
  lists an environment or starts git. It then answers the branch of scopes.md, Resolution: the default from the
  invocation directory, `--all`, names, or `--changed`. Every name is resolved before it answers, so a refusal answers
  no scope. A standalone's name and `workspace` are `Unknown`; a repository declared as both project and standalone
  resolves as the project; a name that is both a project and an environment is `Ambiguous`. When every name is a glob
  and none matched it answers `Resolution::NoMatch`.
- `--changed` finds the repository top with `git rev-parse --show-toplevel` from the invocation directory as given,
  reads `git --no-optional-locks status --porcelain -z`, takes the upstream or else `origin/<main_branch>` as the base,
  and reads `git diff --name-only -z <base>..HEAD`, as Changed set gives them. A git call that fails answers nothing;
  one that cannot be started also writes one Debug record of origin `lint`. No base means no unpushed paths and no
  message.
- `invocation_cwd` answers a non-empty `WINTER_INVOCATION_CWD` as given, else `cwd`. `report_env` sets `winter.env`
  through the tracer when exactly one environment matches the leading segments of the names, and writes the Debug record
  of Trace attribute when the configuration or the environments cannot be read.
- `termination.rs` gains `LintScopeError` with its four variants and messages. `checks::strip` becomes `pub(crate)`.
- `COMMAND_FILE_NAMES` gains `"lint::scopes"`, its exact-list unit test one name longer, and
  `context/architecture/structure.md` gains the `lint/scopes.rs` row of lint.md, Domain, and a `lint.rs` row naming
  `LintError` and the `scopes` child, toward the `lint.rs` row of lint.md.
- `lib.rs` re-exports `LintError`, `LintScopeError`, `Request`, `Resolved`, `Resolution`, `invocation_cwd`,
  `report_env`, and `resolve` by name for the component tests, as `context/architecture/structure.md`, Modules, has it
  for the `checks` re-exports no command reaches yet. `Request`, `Resolution`, and `resolve` take the aliases
  `LintRequest`, `LintResolution`, and `resolve_lint_scopes` of lint.md, Domain, since the facade already exports those
  names.

## Acceptance

- Component tests (`workspace:component-test`) over a fixture workspace with projects `api` then `web`, a standalone
  `tools`, and environments `alpha` and `beta`, `alpha` at the lower index, each holding worktrees of both projects:
  - From `<root>/alpha/api/docs` with no name: one `Env` scope labelled `env: alpha` with paths `<root>/alpha/api` and
    `<root>/alpha/web`.
  - From `<root>`, from `<root>/projects/api`, and from a directory outside the root, with no name, and with `--all`
    from `<root>/alpha/api`: one `All` scope labelled `all envs` with paths `alpha/api`, `alpha/web`, `beta/api`, and
    `beta/web` under `<root>`, in that order.
  - Names `web`, `api`, `beta`: scopes `repo: api` with path `<root>/projects/api`, `env: beta`, and `repo: web`, in
    that order. The glob `a*`: `env: alpha`, then `repo: api`. The glob `zz*` alone: `NoMatch`; `zz*` with `api`: the
    one scope `repo: api`.
  - `tools`, `workspace`, and `ghost` are each `Unknown`; `api ghost` answers `Unknown` for `ghost` and no scope.
- A component test: in a fixture with an environment named `api`, the name `api` is `Ambiguous` with the message
  `` `api` matches both a repo and an env — rename one to disambiguate ``; a repository declared as both a project and a
  standalone resolves as `Repo`.
- A component test with the stand-in git of `crates/core/tests/support/stand_in_git.rs` on the pinned `PATH`: `api` with
  `--all` is `Exclusive` with the message `a scope name, --all are mutually exclusive`, and all three give
  `a scope name, --all, --changed are mutually exclusive`; the stand-in records no call.
- Component tests with git, in a repository whose branch tracks an upstream one commit behind: a staged file, an
  unstaged edit, an untracked file, an untracked directory `notes/` holding a file, a staged rename `old.md` to
  `moved.md`, and a file only in the unpushed commit give one `Changed` scope labelled `changed (<top's name>)`. Its
  paths hold each of those files once, `<top>/notes` for the directory, `<top>/moved.md` and not `<top>/old.md`, with
  the working-tree paths before the unpushed one.
- Component tests: with no upstream, the unpushed paths are those of `origin/<main_branch>..HEAD`; with neither, the
  paths are the working-tree ones alone and nothing is written to stderr; a clean repository level with its upstream
  gives a `Changed` scope with no path; from a directory in no repository the answer is `NotInRepository` whose message
  names the directory as given.
- A component test: a candidate environment directory without read permission answers `LintError::Internal`.
- Unit tests (`workspace:unit-test`) with a scripted program port: the status call is
  `git --no-optional-locks -C <top> status --porcelain -z`; a status call that cannot be started gives the unpushed
  paths alone and one Debug record `git status --porcelain -z failed in <top>: <failure>`; a porcelain field shorter
  than 4 characters is skipped, and the field after an `R` or `C` entry is skipped.
- Unit tests of `invocation_cwd`: a set value is answered as given, relative or absolute; an empty or unset one answers
  `cwd`.
- Unit tests of `report_env` over `MemoryFiles` with a recording tracer: `alpha/x` sets `winter.env` to `alpha`; a
  segment matching two environments, `ghost`, and `workspace/x` set nothing; a configuration that does not parse sets
  nothing and writes one Debug record `could not report the command's target env: <cause>`.
- The architecture tests (`workspace:architecture`) pass with the `lint::scopes` name and the `lint/scopes.rs` row.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The shape check of names, the load, and the run over the scopes: `lint-run`.
- `CommandError::Lint` and the refusal's exit: `lint-command`.
