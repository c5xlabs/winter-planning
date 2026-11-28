# Workspace engineering requirements

For Winter Workspace.

## What already holds

- `engineering:rust-product-clis` and `engineering:release-versions` bind Workspace without a separate language or
  release policy. `product:governed-context`, `decision:shared-context-governance`, and `decision:context-dogfooding`
  govern its contributor context; Rust conventions follow that governance, not copied Python tool requirements.
- `engineering:cli-runtime-baseline` supplies shared CLI targets and OS/libc compatibility; Workspace owns only its
  provider-specific support and external runtime prerequisites under `decision:supported-systems`.
- `decision:rust-replacement`, `decision:rough-parity`, `decision:functional-parity`, `decision:visible-gap-policy`, and
  `decision:requirements-first` establish the replacement scope: functional parity with the reference tool, specified
  before slices. `epic:parallel-workspaces/component-runtime` owns the command surface, results, and output contracts,
  with reproducible development, test facilities, dependency checks, and contributor guidance.
- `decision:platform/launcher-shim/component-boundary` keeps Workspace behind a separate executable. Platform owns
  discovery and version selection: Workspace runs only from the version cache with a `component.toml` manifest under
  `decision:platform/launcher-shim/component-discovery`, and a workspace pins its release in its own
  `.winter/config.toml` under `decision:platform/launcher-shim/version-selection`. The shim reads only the agreed pin
  field, not Workspace's configuration model; Hub and Runner never read this file. The foundation's sample is not a
  production protocol.
- Workspace is one binary invoked directly under `decision:rust-replacement`; it reads no `component.toml`, `.winterrc`,
  or launcher handoff metadata. Platform's launcher decisions do not bind it.
- `decision:platform/version-cache` owns the released-component cache. `decision:shared-release-capability` and
  `product:homebrew-installation` supply the shared release and installation baseline;
  `epic:rust-adoption/workspace-release` owns Workspace integration, not ordinary development prerequisites.

Source alignment and unresolved ownership are recorded in
[research findings](./research/strategy-alignment/findings.md).

## Explicit application wiring (engineering:composition-root)

An explicit composition root binds collaborators and supplies them through constructors or explicit call arguments;
Workspace uses neither a DI container nor a service locator. Services do not construct hidden collaborators, and runtime
creation dependencies are explicit factories rather than access to the application graph.

## Domain and external-system boundaries (engineering:domain-io-boundaries)

Domain behavior consumes domain values and narrow module configuration, not the whole application configuration schema;
configuration loading and whole-workspace reconciliation are explicit exceptions. External I/O stays behind declared
adapter seams, with read-only authority separated from mutations whose ordering and safety belong to domain services.

## Typed operation results (engineering:typed-outcomes)

Domain results distinguish completion, refusal, and partial execution with typed outcomes and structured target state;
operational failures retain typed causes rather than becoming success booleans or message parsing. Handling and
rendering occur at the boundary that recovers or reports the failure, without repeated catch-log-propagate noise. Serves
`product:explain-results`.

## Winter-owned provider contracts (engineering:provider-contract)

Every service provider is built into the binary (`decision:builtin-service-providers`) and implements Winter-owned
operations through one interface; callers cannot depend on arbitrary backend flag passthrough. Provider-specific
translation stays behind the adapter, not in domain orchestration or a second public command contract.

## External code boundary (engineering:external-code-boundary)

Workspace never loads extension code into its process or delegates unfinished behavior to the legacy CLI; first-party
behavior, including the built-in providers, has no Python runtime obligation under `decision:rust-replacement`. External
extensions run as separate programs behind the invocation contract; user-owned programs retain their own runtime
choices.

## Explicit shell execution (engineering:process-execution)

Process execution uses native argument vectors without a shell by default. Shell evaluation happens only for an entry
that workspace configuration or an extension manifest declares as a command line, at the seams the invocation contract
spec lists, and is never inferred from other text; the spec states each such seam's environment, and nothing claims to
prevent the shell from expanding values present there.

## Concurrent authoritative state (engineering:concurrent-state-safety)

Conflicting authoritative updates are serialized or refused, and successful concurrent updates cannot silently overwrite
one another; independent scopes retain separate mutable state and resource ownership. Failed or interrupted writes leave
valid committed state or a diagnosed recoverable transition, not truncated authoritative files or an unreported partial
mutation. Serves `product:preserve-unrelated-work` and `product:explain-results`.

Acceptance:

- Competing same-scope operations do not lose an accepted update or report an inconsistent state as complete.
- Injected interruption and write failures preserve recoverable authoritative content; cross-system partial effects are
  recorded rather than presented as a transaction that never happened.
- Concurrent different-scope operations do not replace each other's state or claim each other's managed resources.

## Bounded parallel fan-out (engineering:bounded-fan-out)

Commands that reach remotes or probe many repositories run at most four repository tasks at once, and status probes at
most eight; work on worktrees that share one Git store runs one after another after that store's single refresh. Push
and every command that moves pointers or removes files act on one repository at a time. Events stream as each target
completes, and final documents list targets in configuration order. Serves `product:explain-results` and
`product:preserve-unrelated-work`.

Acceptance:

- Raising the number of selected repositories never raises concurrent Git processes past the bound.
- Parity scenarios compare parallel events per target, not as one ordered stream.

## TOML through the Rust library (engineering:toml-library)

TOML files are parsed with the `toml` crate and edited with `toml_edit`, or with a line edit where a made decision fixes
lines, such as `decision:parallel-workspaces/repository-catalog/removal-comment-extent`, whose result is checked to
parse to the intended values before it is written; no code reproduces a Python TOML library's acceptance, error text, or
layout, and a parse or serialise failure reaches the user as that library's error inside the spec's error type. A spec
states a TOML file's contract as the values it holds, plus only the lines a made decision fixes, under
`decision:toml-parity`.

Acceptance:

- Every TOML file the binary writes is accepted by the next load and deserializes to the values its spec states.
- No spec or test requires the bytes of a written TOML file to equal the reference tool's, beyond lines a made decision
  fixes.

## Bounded, non-interfering observability (engineering:observability-isolation)

Observability preserves operation context across parallel work and nested invocations without leaking secrets, raw
arguments, configuration values, or command output into span attributes, or invocation trace context into managed
service launches. Exporter failure cannot change operation outcomes or wait indefinitely at exit; exporter shutdown is
bounded by the finite budget chosen in `decision:observability-shutdown` so failed telemetry cannot hang command exit.
