# Lint

The `winter lint` command: its entry, the run over the resolved scopes, the human report, the `--json` events, the
counts, and the exit. Scopes are [scopes.md](./scopes.md)'s, the `core` checks
[builtin-checks.md](./builtin-checks.md)'s, and the `[lint.ignore]` pass [exemptions.md](./exemptions.md)'s. The
workspace and extension lint programs are started by the runners of invocation-contract.md, Check results, under its
Seams, Script preflight, and Finding protocol, with no deadline and no output limit
(`decision:agent-ready-operation/execution-policy`). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

invocation-contract.md is
[../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md);
command-surface.md, output-formats.md, and results-and-exit-codes.md are those of
[../../../../delivered/parallel-workspaces/component-runtime/spec/](../../../../delivered/parallel-workspaces/component-runtime/spec/);
extension-set.md is
[../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md);
provider-contract.md is
[../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md).

## Domain

```rust
// crates/core/src/lint.rs — the entry of `winter lint`; declared by one `mod lint;` in lib.rs, children under lint/
pub use scopes::Request;   // the command file names lint::Request, never a child of lint
// engineering:quality-read-authority: no lock is taken and no file written; the only children are the git reads of
// scopes.md and builtin-checks.md and the lint programs. Each built-in provider's `declared` reads its own file.
pub struct Summary { pub contributors: usize, pub total: usize, pub fails: usize, pub warns: usize,
                            pub ignored: usize }
pub enum LintEvent<'e> {
    Started(&'e Resolved),                    // scopes.md
    Finding(&'e LintFinding),
    Ignored(&'e LintFinding, &'e IgnoreRule), // exemptions.md; sent whether or not --show-ignored was given
    Finished(&'e Summary),
}
// The command's sink, called once per event as it is reached, with the entry's diagnostics for a row of stderr.
// An Err ends the run with that ending.
pub type LintSink<'s> = dyn FnMut(&LintEvent<'_>, &mut Diagnostics<'_>) -> Result<(), Termination> + 's;
pub enum LintEnd { NoMatch(Vec<String>), Completed { failed: bool }, Stopped(Termination) }
#[derive(Debug, thiserror::Error)]
pub enum LintError {
    #[error(transparent)] Selection(SelectionError),     // pattern_match::bare_name
    #[error(transparent)] Scope(LintScopeError),         // scopes.md
    #[error(transparent)] Config(Box<ConfigError>),
    #[error(transparent)] Internal(Box<InternalError>),
}
// Builds DispatchPorts from `host`, `interrupts`, `env`, its loaded workspace, and one services::builtin() list,
// as context/architecture/changes.md has an entry that loads the workspace itself do; it defers no interrupt.
pub fn run(ports: &Ports<'_>, host: &dyn ProviderHost, interrupts: &Interrupts, env: &ProcessEnv,
    diagnostics: &mut Diagnostics<'_>, cwd: &Path, request: &Request, sink: &mut LintSink<'_>)
    -> Result<LintEnd, LintError>;
```

```text
# crates/core/src/termination.rs — shared edit: CommandError gains Lint(#[from] LintScopeError), as
# results-and-exit-codes.md lists it; LintScopeError is scopes.md's
# crates/core/src/checks.rs — shared edit: `lines` and `strip` become pub(crate) (builtin-checks.md)
# crates/core/src/services.rs, services/commands.rs — shared edit: `catalog` moves from services/commands.rs to
# services.rs, pub(crate) and unchanged (builtin-checks.md); structure.md's `services.rs` row gains it
# context/architecture/structure.md — shared edit: the `fancy-regex` row gains lint's uses, the patterns of
# builtin-checks.md, extractability, and the glob of exemptions.md; the four rows below
# crates/dev/src/architecture.rs — shared edit: COMMAND_FILE_NAMES gains "lint::scopes", "lint::builtin", and
# "lint::ignore" (context/architecture/changes.md, A module only a domain entry may call)
# crates/core/topics/lint.md — the command's topic, referenced from root.md: SCOPES and the default scope, --all,
# --changed and the evidence it reads, the three core checks, contributed checks, [lint.ignore] rules and
# --show-ignored, the --json events, and the exit
# crates/core/src/lib.rs — the items above are `pub` inside the crate-private `lint`, and lib.rs re-exports them for
# component tests, as context/architecture/changes.md, A domain module, has it, so no slice leaves dead code: from
# lint, run as run_lint, Summary, LintEvent, LintSink, LintEnd, LintError; from lint::scopes, Request as
# LintRequest, Resolved, Resolution as LintResolution, invocation_cwd, report_env, resolve as resolve_lint_scopes;
# from lint::builtin, CORE, extractability, file_size, required_services, effective_bytes; from lint::ignore,
# IgnoreRule, Origin, Outcome as IgnoreOutcome, Exemptions, PathGlob, GlobError, compile as compile_glob; and
# LintScopeError joins the termination list. An alias is taken where the facade already exports the name
```

| structure.md row  | Text                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `lint.rs`         | The entry of `winter lint`: `run` with `Summary`, `LintEvent`, `LintSink`, `LintEnd`, and `LintError`, and the re-export of `scopes::Request`; its children `scopes`, `builtin`, and `ignore` are `pub(crate)` submodules no command file names. It may call `lint::scopes`, `lint::builtin`, `lint::ignore`, `pattern_match`, `config_load`, `extensions`, `graph`, `checks`, `services` for `builtin`, `services::dispatch` for `DispatchPorts`, `services::host` for `ProviderHost`, `diagnostics`, `process` for `ProcessEnv` and `Interrupts`, `termination` for `Termination` and its error types, and the ports it is handed |
| `lint/scopes.rs`  | The `pub(crate)` submodule of `lint`: `Request`, `Resolved`, `Resolution`, `invocation_cwd`, `report_env`, and `resolve`, the scopes of one run and the `--changed` set. It may call `lint` for `LintError`, `config_load`, `config_model`, `environments`, `state_registry`, `workspace_files`, `git`, `pattern_match`, `checks`, `diagnostics`, `logging`, `process` for `ProcessEnv`, the error types of `termination`, and the ports it is handed                                                                                                                                                                               |
| `lint/builtin.rs` | The `pub(crate)` submodule of `lint`: `CORE`, the checks `extractability`, `file_size`, and `required_services`, `effective_bytes`, the Markdown walk, and `PRUNE`. It may call `config_file`, `config_model`, `workspace_files`, `checks`, `git`, `services` for `active`, `declared_index`, `ReadDeclared`, and `catalog`, `services::dispatch` for `DispatchPorts`, `diagnostics`, `logging`, `termination` for `repr`, and the ports it is handed                                                                                                                                                                               |
| `lint/ignore.rs`  | The `pub(crate)` submodule of `lint`: `IgnoreRule`, `Origin`, `Outcome`, `Exemptions`, `PathGlob`, `GlobError`, and `compile`, the `[lint.ignore]` pass. It may call `lint::builtin` for `PRUNE`, `config_file`, `config_merge`, `config_model`, `workspace_files`, `checks`, and the file port it is handed                                                                                                                                                                                                                                                                                                                        |

```text
# Debug records: each of these logger.debug sites of the reference is one Record { level: Debug, origin: "lint",
# only_when_switched: false } with the reference's message, through the entry's diagnostics:
# modules/lint/internal/gitignore_repository.py:118,124,168 (builtin-checks.md, file-size),
# modules/lint/scope_resolver.py:263 (scopes.md, Changed set),
# modules/service/service_catalog_service.py:172-186 (builtin-checks.md, required-services)
```

## Interfaces

### Command

```text
# crates/core/src/commands/lint.rs — command-surface.md's `lint` row; reference: modules/lint/command.py:15-81
args      SCOPES: zero or more values; --all, --changed, --json, --show-ignored: ArgAction::SetTrue each
call      lint::run(&Ports { files, writer: file_writer, programs, tracer } of cx, cx.host, cx.interrupts, cx.env,
          &mut Diagnostics { err: cx.err, log: cx.log }, cx.cwd, &request, &mut sink)
map       Err Selection, Scope      -> Termination::Command (CommandError::Selection, CommandError::Lint)
          Err Config, Internal      -> Termination::Config, Termination::Internal
          NoMatch(names)            -> output::line(cx.out, "No scope matched: <names joined by " ">"), unstyled,
                                       under --json too (output-formats.md, JSON-mode departures); Success
          Completed { failed }      -> Reported when failed, else Success
          Stopped(ending)           -> ending
sink      --json: Writing JSON, below; else Human report, below. Ignored is dropped without --show-ignored
          (modules/lint/lint_reporter.py:238-261)
```

### Run

```text
# reference: modules/lint/command.py:70-81; handler.py:47-73; lint_service.py:41-78
0 winter.env scopes::report_env(ports, diagnostics, cwd, &request.names) (scopes.md, Trace attribute)
1 shape      pattern_match::bare_name per name, in the order given -> LintError::Selection, before the load
2 load       config_load::load(files, cwd) -> LintError::Config
3 resolve    scopes::resolve(ports, diagnostics, &workspace, cwd, &invocation_cwd(env, cwd), &request);
             NoMatch -> LintEnd::NoMatch with the names as given; every scope is resolved before the first one runs
4 once       set := extensions::resolve(files, &workspace) (extension-set.md)
             graph := graph::build(files, &workspace, &set); adjacency := graph.adjacency(), borrowing graph
             cli := host.executable(), the WINTER_CLI of invocation-contract.md, Seams
             exemptions := Exemptions::new(files, &workspace.root)
5 per resolved scope r, in resolution order; scope := &r.scope:
    Changed, no path   Started, then Finished(0, 0, 0, 0, 0); no check runs and no program starts
                       (handler.py:62-66)
    Started
    outcomes           extractability, file-size, required-services: one outcome each, source "core", always
                       ++ checks::run_workspace_lint(ports, &workspace, cli, scope), when Some
                       ++ checks::run_extension_lint(ports, &workspace, &set, cli, scope)
                       # product:quality-contributed-checks
    out                exemptions.apply(every outcome's findings, in outcome order, scope)
    Finding            each of out.kept, then each of out.diagnostics
    Ignored            each of out.ignored, in order
    Finished(summary)
    an Err from the sink -> LintEnd::Stopped(it), nothing more runs
6 end        Completed { failed: some scope's summary has fails > 0 }; warnings never fail the run
```

```text
# decision:agent-ready-operation/context-quality/contributor-accounting; reference: lint_service.py:53-77
contributors   the number of outcomes: 3, plus 1 when the workspace declares lint scripts, plus 1 per extension
               with lint scripts or a manifest that failed to load; 0 only for an empty --changed scope
total          len(kept) + len(diagnostics)
fails, warns   among those, status fail, status warn; a pass finding counts in total alone
ignored        len(ignored), with or without --show-ignored
```

### Writing JSON

Shape C of output-formats.md: one `Results::event` per event, each flushed as it is written; `started` is written before
the scope's checks run, the rest after them.

```text
# product:quality-exemption-accountability; reference: modules/lint/lint_reporter.py:37-47,186-235
started   {"type": "started", "scope": "all" | "repo" | "env" | "changed", "label": <label>,
           "paths": [<scope.paths, absolute, as resolved by scopes.md>]}
finding   {"type": "finding", "source": <string>, "check": <string>, "status": "pass" | "warn" | "fail",
           "message": <string>, "file": <string> | null, "line": <integer> | null, "remediation": <string> | null}
ignored   the keys of finding, "type": "ignored", and "rule": <the rule's label>; only with --show-ignored
finished  {"type": "finished", "contributors": <int>, "total": <int>, "fails": <int>, "warns": <int>,
           "ignored": <int>}
```

### Human report

One block per scope, written when its Finished arrives, from that scope's events alone. Styles are written only where
the stream is a terminal (output-formats.md, Human output); `output.rs` gains `green`, `yellow`, `red`, and `cyan`
beside `dim` and `bold`, a shared edit.

```text
# reference: modules/lint/lint_reporter.py:9-183
# per scope; the reference's cumulative reprint (handler.py:41-46) is layout (decision:functional-parity;
# output-formats.md, Human output)
header       "lint scope: <label>"
none         contributors 0 -> "no lint checks are contributed by any installed extension", yellow; when the scope
             also has no Finding, no Ignored event, and ignored 0, the block ends here
groups       per source in the order its first Finding arrived: "", "[<source>]", then each of its findings:
               "  <glyph> <check>[ <location>][ — <message>]"     location: "<file>:<line>", or "<file>" without a
                                                                 line, or none without a file; message when non-empty
               a fail with a non-empty remediation, after it: "      → <remediation>"
             glyph: "✓" pass, green; "!" warn, yellow; "✗" fail, red
ignored      Ignored events present: "", "[ignored]", then per rule in the order it first matched: "  <label>", cyan,
             then each finding it matched: "    - <check>[ <location>][ — <message>]", the "-" in the finding's
             status colour; no remediation
footer       "", then
               fails > 0   "✗ <fails> fail / <warns> warn / <total> finding(s)[ / <ignored> ignored]"; the empty line
                           and this one on stderr, through diagnostics::notice, unstyled (lint_reporter.py:170-177)
               warns > 0   "! <warns> warn / <total> finding(s)[ / <ignored> ignored]", yellow
               else        "✓ no findings[ / <ignored> ignored]", green
             "[ / n ignored]" appears when ignored > 0
```

```text
lint scope: env: alpha

[core]
  ✗ file-size alpha/api/docs/guide.md — alpha/api/docs/guide.md: 13021 effective bytes (15880 raw) exceeds the reference threshold of 12000 effective bytes
      → Trim or split this file to bring it under 12000 effective bytes — whitespace runs and repeated rule characters are already normalized away, so reformatting alone will not move it. Override the threshold in .winter/config.toml under [core_checks.file_size] reference_bytes.
  ! lint-ignore .winter/config.toml — stale ignore rule — workspace [lint.ignore] paths = "old/**" matches no file in the repo

[ignored]
  api [lint.ignore.checks] file-size = "fixtures/**"
    - file-size alpha/api/fixtures/big.md — alpha/api/fixtures/big.md: 20480 effective bytes (20480 raw) exceeds the reference threshold of 12000 effective bytes

✗ 1 fail / 1 warn / 2 finding(s) / 1 ignored
```

### Exit

```text
# product:quality-exemption-accountability; reference: modules/lint/handler.py:56-73, command.py:78-81
0     every scope ran and none has a failing finding, warnings and suppressed findings included; an empty --changed
      scope; every name a glob that matched nothing
1     Reported: some scope has a failing finding, every scope still reported
1     Command: an empty or "/"-holding SCOPES name, Exclusive, Ambiguous, Unknown, NotInRepository; stdout empty
1     Config, Internal: results-and-exit-codes.md
```
