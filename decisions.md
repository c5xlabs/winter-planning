# Suite decisions

## Shared release policy baseline (decision:release-policy-baseline)

**Decider:** product owner and engineering

Initial releases adopt from Blizzard's `initiative:fleet/release-engineering` the candidate published first and promoted
to stable from its source with only the version changed, change notes committed with each change and assembled upgrade
notes first, build provenance attestations on every published asset, and a maintainer's release tag as the approval;
compatibility is judged against released versions, not the previous commit. The weekly train, per-release branches and
patch lines, feature flags, and automated compatibility-floor checks stay product-specific, adopted when a product has
released users to protect, because a product's first release has no earlier release to measure against.

## Shared CLI runtime baseline (decision:shared-cli-runtime-baseline)

Platform, Workspace, and Rust Fleet CLIs share the release target and minimum OS/libc policy under
`engineering:cli-runtime-baseline`, rather than choosing separate product baselines. Shared release enablement settles
the minimum versions in `decision:platform/release-automation/release-build-baseline`; product-specific provider
prerequisites remain separate, and Foundation's CI images do not become minimum supported release systems.

## Shared release capability (decision:shared-release-capability)

**Decider:** product owner and engineering

Platform owns `epic:platform/release-automation` as shared release enablement for Platform, Workspace, and Fleet, while
each product owns its artifact-specific integration and releases independently. Consumer release epics and milestones
declare their dependency using the existing planning conventions, not project-wide development blockers; existing
Blizzard releases continue until deliberately migrated.

## Release versioning (decision:release-versioning)

**Decider:** product owner and engineering

Use Semantic Versioning per independently shipped product/release unit, rather than a suite-wide number or a mandatory
version per executable, so release coordination follows actual delivery boundaries. CLI tools, services, daemons,
backends, and bundled web apps released together share the unit's version; split versions only for genuinely independent
releases, with compatibility specified separately and version rules defined in `engineering:release-versions`.

## Shared release governance (decision:shared-release-governance)

**Decider:** product owner and engineering

Establish shared package, versioning, and release governance in the new `c5xlabs/winter-context`, drawing selectively
from Blizzard's `initiative:fleet/release-engineering` rather than requiring each product to invent its own process.
Separate shared policy from product-specific tooling, cadence, and compatibility surfaces, so
`epic:platform/release-automation` can implement the applicable baseline with `cargo-dist` without importing Blizzard's
entire release system.

## Shared context governance (decision:shared-context-governance)

**Decider:** product owner and engineering

Establish a fresh `c5xlabs/winter-context` as shared engineering governance for Winter and Blizzard applications under
`winter-canon`, separating common conventions from language- and application-type-specific rules and selectively
curating content rather than transferring or wholesale-merging the existing context repositories. Adoption is
incremental: establish the minimum shared baseline needed by `epic:platform/cli-foundation` first, keep existing
consumers on their current governance until deliberately migrated, and sunset `paul-gross/winter-context` and
`blizzard-context` only after their consumers have moved.

## Context dogfooding (decision:context-dogfooding)

Every project uses the suite's own `winter-canon`-governed context structure for development and review rather than
separate, ad hoc setup and extension documents, so the suite exercises the conventions it supports. Each application's
own canonical context may live in a dedicated `{name}-context` repository or its root-relative `./context`.

## Homebrew channel (decision:homebrew-channel)

The suite's initial Homebrew channel is `c5xlabs/tap`, backed by `c5xlabs/homebrew-tap`, with each CLI installed through
`brew install c5xlabs/tap/<name>` using prebuilt release artifacts rather than compiling on the user's machine. After
verified assets are published, automation with narrowly scoped credentials submits formula-update PRs for maintainer
approval, keeping installation updates explicitly reviewed while the release process is established.

## Reference crashes (decision:reference-crashes)

**Decider:** product owner

A Rust product CLI that replaces a Python tool does not reproduce that tool's crashes. Where the Python tool ends a
command with an unhandled exception and a traceback, the Rust CLI handles the case as one of its own failures: it names
what failed and why through its ordinary error output, and, when the failing item can be left out without changing
anything else the command does, it leaves that item out and goes on; otherwise the command fails as its other failures
do. The spec of the epic that owns the behaviour states which applies, and the difference is a registered deviation of
that epic under this decision, with no separate question to the product owner. A backtrace is development tooling, not
output: a Rust CLI shows one only through Rust's own switches, `RUST_BACKTRACE` and `RUST_LIB_BACKTRACE`, after a
failure it did not expect, as `decision:parallel-workspaces/component-runtime/internal-failure-rendering` gives for
Workspace.
