# Context quality requirements

For `epic:agent-ready-operation/context-quality`.

## Select the content to check (product:quality-content-scope)

An author can check one feature environment, one project's source checkout, several of either, or every environment, and
is told which content each result covers.

Acceptance:

- With no scope, lint checks the feature environment holding the caller's working directory, or every feature
  environment when the caller is outside one, as `decision:agent-ready-operation/context-quality/cwd-default` sets;
  `--all` checks every environment's project worktrees.
- A scope name is a project repository, which checks its source checkout, or a feature environment, which checks its
  project worktrees; standalone repositories and the workspace root are never scopes.
- A name that is both a repository and an environment, a literal name that is neither, and more than one of names,
  `--all`, and `--changed` are each refused with a message naming the cause, exit 1.
- When every name is a glob and none matches, one plain-text line names the patterns and the command exits 0, even under
  `--json`.
- Each selected scope is checked and reported in turn under a header naming it.

## Check dirty and unpushed work (product:quality-changed-content)

An author can check only the files they are about to publish in the repository they are working in.

Acceptance:

- `--changed` checks the files of the git repository holding the caller's working directory that are staged, unstaged,
  or untracked, plus those that differ between the upstream branch, or `origin/<main_branch>` when there is no upstream,
  and `HEAD`; a renamed file is checked at its new path.
- Outside a git repository, `--changed` is refused with a message, exit 1.
- When git cannot report the working-tree changes, or no comparison branch exists, the run checks what it could
  establish, without a message, as `decision:agent-ready-operation/context-quality/changed-evidence` sets.
- An empty changed set reports the scope with no checks run and exits 0; no lint program is started with an empty scope.

## Know which checks ran (product:quality-check-catalog)

An author can see which built-in checks ran and what each found.

Acceptance:

- Three built-in checks, reported under `core`, always run: `extractability`, `file-size`, and `required-services`.
- `extractability` reports a reference or eager import that reaches a module the owner does not declare in `requires`,
  or that reaches a module not installed and not declared, a core module that reaches outside the core, and each
  dependency cycle; a reference to a module the owner declares is never reported, installed or not; fenced code blocks
  and blocks marked `<!-- winter-lint:example -->` are skipped.
- `file-size` measures each Markdown file in scope in effective bytes, which ignore formatting padding, against the
  injected threshold when the file is eagerly imported from the workspace root and the reference threshold otherwise,
  both set under `[core_checks.file_size]`; a failure names the file, its effective and raw sizes, and the threshold.
  Files found by walking a checked repository checkout that git ignores are not measured, and a file is kept when git
  cannot answer.
- `required-services` reports each `required_services` entry written in `.winter/config.toml` that is not
  `<scope>/<service>` or names no service of the active providers' catalog, with near-miss suggestions, and warns when
  entries exist but no provider is active.
- These checks behave as `decision:agent-ready-operation/context-quality/builtin-checks` sets where the platform changes
  their inputs.

## Add trusted scoped checks (product:quality-contributed-checks)

A workspace or extension owner can add convention checks that run over the author's selected content.

Acceptance:

- The workspace's `lint` programs run under the `project` source and each adopted extension's under its resolved prefix,
  or its name when its manifest fails to load, receiving the selected paths, as the executable-extensions invocation
  contract gives them; under `adopt_extensions = "none"`, no extension program runs.
- A missing, non-executable, or failing program, its malformed output lines, and an extension manifest that fails to
  load each become a finding of that source, without discarding any other source's findings.
- Programs are trusted and run as the reference tool runs them, with no sandbox and no time limit, under
  `decision:agent-ready-operation/execution-policy`.

## Suppress only the intended findings (product:quality-scoped-exemptions)

An author can exempt known fixtures or illustrative content while unrelated checks stay live.

Acceptance:

- A repository's `winter-ext.toml` `[lint.ignore]` exempts paths of that repository for every check (`paths`) or for one
  named check (`checks`), and is read from the checkout being checked, as
  `decision:agent-ready-operation/context-quality/check-source-precedence` sets.
- The workspace's `[lint.ignore]`, from `config.toml` with `config.local.toml` over it, exempts paths of the workspace
  root (`paths`, `checks`), whole project repositories (`repos`), and paths within one named project repository
  (`repo."<name>"`), so a repository without a manifest can still be exempted.
- Path patterns are matched against the path within the repository; `*` and `?` stay within one directory and `**` spans
  any number.
- A finding without a file, including a program's failure, is never suppressed.
- Exemptions apply after the checks run; they never skip a check or narrow the paths a program receives.

## Audit exemptions and the result (product:quality-exemption-accountability)

An author can see what a clean result left out, repair exemptions that no longer match anything, and act on the overall
outcome.

Acceptance:

- Suppressed findings never fail the run and are counted in the result; `--show-ignored` lists each with the rule that
  matched it.
- A rule that matches no file in its repository, or one that suppressed nothing although the content it covers was
  checked, is a `lint-ignore` warning; a rule whose content was outside the run says nothing.
- An unknown key, a value of the wrong type, an empty pattern, or an unknown repository name is a `lint-ignore` warning,
  and an unreadable `winter-ext.toml` or configuration file a `lint-ignore` failure, each suppressing nothing, as
  `decision:agent-ready-operation/context-quality/ignore-failure-severity` sets.
- The human report groups findings under a `[source]` heading with check, file, line, and message, a remediation only
  for a failure, and ends each scope with its counts; `--json` writes `started`, `finding`, `ignored`, and `finished`
  events per scope, `ignored` only with `--show-ignored`, where `finished` carries `contributors`, `total`, `fails`,
  `warns`, and `ignored`, counted as `decision:agent-ready-operation/context-quality/contributor-accounting` sets.
- The command exits 1 when any scope has a failing finding, and 0 otherwise; warnings alone never fail it.
