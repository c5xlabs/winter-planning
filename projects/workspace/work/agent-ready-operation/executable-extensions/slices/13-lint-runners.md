---
name: lint-runners
external: github:paul-gross/winter#616
depends-on:
  - finding-protocol
  - script-preflight
  - script-invocation
  - epic:agent-ready-operation/extension-declarations
---

# Run the workspace's and each extension's lint scripts for one scope

Adds `LintCheckOutcome`, `LintScopeKind`, `LintScope`, `run_workspace_lint`, and `run_extension_lint` of
[invocation-contract.md](../spec/invocation-contract.md), Check results. They start the two lint check rows of Seams,
captured, one script at a time in declared order, for one resolved scope. Every outcome becomes findings: the preflight
refusals, the start failure, and the manifest failure, as the lint column of Script preflight and Check results give
them. Delivers the lint runners of the check-outcome bullet of `product:controlled-execution` and its continuation
bullet for lint: a failing script or extension never stops a later one. Under
`decision:agent-ready-operation/execution-policy` the scripts run with no deadline and no output limit. The membership
and adoption are those of
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md), and the
manifest failure is that of
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md),
Failure handling. Nothing calls the runners until `epic:agent-ready-operation/context-quality` adds `winter lint`.

## Change

- `checks.rs` gains `LintCheckOutcome`, `LintScopeKind`, and `LintScope` with the spec's fields. A contributor that
  declares no lint script gets no outcome, and one whose scripts ran clean gets an outcome with no findings, so the two
  stay apart.
- `run_workspace_lint` answers `None` when the workspace declares no lint script. Otherwise it answers one outcome with
  source `project`, holding the findings of each script in declared order. Each script is preflighted against the root
  and run with the workspace lint row's call, given `cli` and the scope.
- `run_extension_lint` walks `set.extensions` in order. It takes only members with a manifest file for which
  `adopts(mode, e, Lint)` holds. A failed manifest load is one outcome, with source the extension's name, holding one
  `fail` with check `manifest` and the `ManifestError`'s text. A manifest with no lint script adds no outcome. Otherwise
  the extension gets one outcome with source its resolved prefix, holding the findings of each script, each preflighted
  against the extension's source and run with the extension lint row's call.
- A preflight refusal is that script's one `fail` with check `lint`, and later scripts still run. A script that is not
  executable gets a remediation naming the path. A start error is one `fail` whose message says that the program could
  not be started and gives the error's text.
- `lib.rs` re-exports `LintFinding`, `LintCheckOutcome`, `LintScopeKind`, `LintScope`, `run_workspace_lint`, and
  `run_extension_lint` by name, for the component tests, as `context/architecture/changes.md`, A domain module, has it
  for an entry no command reaches yet.

## Acceptance

- Component tests with real scripts: a workspace with two lint scripts, where the first exits 1 with stderr `bad`, gives
  one outcome with source `project`. It holds the first script's findings, then a `fail` with check `lint` and message
  `bad`, then the second script's findings.
- A component test: each script observes `WINTER_CLI` equal to the `cli` passed in, `WINTER_LINT_SCOPE=changed`, and
  `WINTER_LINT_PATHS` holding the scope's two absolute paths joined by `\n`, with cwd at the root. An extension script
  also observes the base five.
- Component tests: a workspace with no lint script answers `None`. An extension whose manifest declares none adds no
  outcome. An extension whose script prints nothing and exits 0 adds an outcome with no findings.
- Component tests: a manifest with `[provides]` gives one outcome with source the extension's name, holding a `fail`
  with check `manifest`, and the next extension still runs. Under `adopt_extensions = "none"` no extension script runs,
  but the workspace's scripts still do.
- Component tests: in a manifest with three scripts, a missing first script gives one `fail` with check `lint`, and the
  second and third still run. A script that is not executable gives a `fail` whose remediation names its path.
- A component test with a fake program port whose `run` fails to start gives one `fail` whose message holds the error's
  text.
- `cargo dev gate slice` exits 0.

## Out of scope

- Resolving scopes, skipping a `--changed` scope with no paths, `[lint.ignore]`, and printing: the `winter lint` command
  of `epic:agent-ready-operation/context-quality`, which also resolves `cli` at its composition root.
