# Workspace decisions

## Provider platform support (decision:supported-systems)

**Decider:** product owner

The docker, process-compose, and tmux providers are supported on Linux. On macOS docker is the provider to use, though
no test runs it there yet; stopping and restarting tmux services is wanted there and tracked by
[winter-workspace#922](https://github.com/c5xlabs/winter-workspace/issues/922), while cleaning up after a crashed
process-compose daemon stays unsupported. For tmux this amends the Linux-only clause of
`decision:running-environments/provider-tmux/recovery-identity`: signalling on macOS is allowed once Workspace can prove
that a process is its own, and an unproven session is still never touched. Minimum OS and libc versions are settled by
`decision:platform/release-automation/release-build-baseline`.

## Command vocabulary (decision:command-vocabulary)

**Decider:** product owner

The command names are the released component's, not the reference tool's, so that each group names what it acts on:

- `ws init` is `setup`, and `ws init NAME` is `env create NAME`; `ws list`, `ws destroy`, `ws clean`, and `ws index` are
  in the `env` group, and `winter env SCOPE` is `env export SCOPE`.
- The other `ws` Git commands are at the root, such as `status`, `fetch`, and `push`, and `merge` takes its targets
  first: `merge TARGET... REF`.
- `winter clean` is `provision clean`, which cleans only with `--confirm-clean`, and `ws update` is `standalone update`,
  with `standalone freeze` for its `--freeze`.
- `ws worktrees`, `ws fingerprint`, `graph`, `agents`, and `space` are `inspect worktrees`, `inspect fingerprint`,
  `inspect dependencies`, `inspect agents`, and `inspect path`.

Other option names, the `--json` shapes, and the exit codes `0`, `1`, `2`, `126`, `130`, and provider passthrough still
follow the reference tool. This overtakes the command names in the delivered epics' specs.

## Slash commands and the tmux agent left out (decision:agent-helpers-left-out)

**Decider:** product owner

The reference tool's slash commands (`/ws`, `/ws-init`, `/ws-fetch`, `/ws-pull`, `/ws-push`) and the tmux extension's
`app-runner` agent are not carried over, because agents run the commands directly and read their guidance from
`winter workspace context`.

## Parity review at the replacement milestone (decision:parity-review)

**Decider:** product owner

The product owner reviews parity once at `milestone:rust-workspace-parity` because the capability epics already test
their own behavior. This supersedes the release responsibility in
`decision:rust-adoption/parity-validation/evidence-ownership`: publishing a package establishes that it installs and
runs, not that it replaces every Python capability.

## Provisioning from workspace configuration only (decision:workspace-provision-handlers)

**Decider:** product owner

Provision handlers are declared only in the workspace configuration's `[provision]` table; an extension manifest's
`[provision]` table, with its dependency, resource, and data handlers, is removed, and a manifest declaring it fails to
load. No extension in use declares one, so provisioning reads no manifest and its milestone needs no extension epic.
Extension-contributed provisioning is left for later, until a use case appears.

## Built-in service providers only (decision:builtin-service-providers)

**Decider:** product owner

Workspace runs services only through its built-in docker, process-compose, and tmux providers, each active when its
`.winter/config/service-<backend>/config.toml` exists. No extension supplies a provider and nothing selects one, so
`[capabilities]`, `capabilities`, the `ext` group, `--service-orchestrator`, `WINTER_SERVICE_ORCHESTRATOR`,
`service describe`, `service ext-services`, the manifest's `[provides]`, `[implements]`, and `orchestrate_services`, and
contributed `[[service]]` definitions are removed. The owner accepts breaking existing workspaces because the external
contract has no user and would otherwise keep binding, versioning, and conformance rules alive for nothing. Contributed
service definitions are left for later, until a use case appears.

## TOML parity is parity of meaning (decision:toml-parity)

**Decider:** product owner

Parity for every TOML file the binary reads or writes is at the deserialized model: file content both libraries accept
means the same configuration, lock, or state in both tools. How a file is parsed and serialised is the Rust TOML
library's — which text it accepts or refuses, its error texts, escapes, and the key, table, and blank-line layout an
edit leaves — so a difference of that kind is no change of function and never a registered deviation, and an edit keeps
what the user wrote only as far as the library does. A made decision may fix lines beyond the library, as
`decision:parallel-workspaces/repository-catalog/removal-comment-extent` does; it is a registered deviation wherever the
reference's lines differ, and no other layout difference is one. This overtakes the clause of
`decision:parallel-workspaces/workspace-configuration/write-conflicts` that edits preserve comments, order, and
unrelated content as in the reference tool. The owner cares about the format of the data, not about the faults of
Python's TOML libraries.

## Development component selection (decision:development-component-selection)

**Decider:** product owner and Platform and Workspace engineering

Engineers and agents build Rust Workspace in their feature-environment worktree and invoke its `winter-workspace`
executable directly, leaving the installed launcher, release selections, and version cache unchanged. The
`winter-workspace` code repository owns discoverable agent/runtime guidance for this workflow, distinguishing direct
Rust invocation from the Python-only `--winter=PATH` compatibility path retained under
`decision:platform/singleton-launcher-succession`, not adding a Rust environment-selection or build-and-run mechanism.

## Functional parity, not byte parity (decision:functional-parity)

**Decider:** product owner

The binary matches the reference tool in function: commands, arguments, and options; configuration files, keys, and
their meaning; on-disk and git state after a command; exit-code meanings; the information in `--json` output; and the
contracts toward other programs. Wording and layout of human output, help, error and warning texts, causes embedded from
a library or the operating system, JSON whitespace and escaping, and behaviour that exists only as an artifact of Python
or its libraries follow idiomatic Rust and need no individual decision.

## Visible gaps are asked, not fixed (decision:visible-gap-policy)

**Decider:** product owner

The binary reproduces the reference tool's observable function by default, defects included; hardening no caller can
observe, such as atomic writes and locks, is allowed. Each change of function — what a command does, accepts, refuses,
writes, or reports as data — is put to the product owner individually and, when accepted, recorded as a decision of the
epic that owns the behaviour; a difference of text or format alone falls under `decision:functional-parity`.

## Configuration transition (decision:configuration-transition)

**Decider:** product owner and engineering

The binary reads and writes `.winter/config.toml`, `.winter/config.local.toml`, `.winter/config.lock`, and
`.winter/state.toml` in the reference tool's formats with no conversion step. A component pin shared with Platform is
not part of Workspace configuration.

## Observability shutdown budget (decision:observability-shutdown)

**Decider:** engineering

Exporter shutdown waits at most 100 ms, as the reference tool does. The cap does not cover name resolution performed
before the exporter starts.

## Initiatives toward parity (decision:parity-initiative)

The rewrite has five outcome-based investments: `initiative:parallel-workspaces`, `initiative:running-environments`,
`initiative:agent-ready-operation`, `initiative:workspace-dashboard`, and `initiative:rust-adoption`. The dashboard is
its own investment because its views wait on different capabilities and reach engineers separately. Rough parity is
their shared `milestone:rust-workspace-parity`, not an initiative containing every capability; epic scope and
requirements remain intact while the folders and references follow these ownership boundaries.

## Parity boundary (decision:rough-parity)

Parity is functional, as `decision:functional-parity` defines it, and is kept under `decision:visible-gap-policy`.
Python's internal structure and its in-process plugin API are not reproduced, and TOML files match in meaning only,
under `decision:toml-parity`; the only other differences of function are the registered deviations, each a made decision
of the epic that owns the behaviour and marked as one in that epic's spec. The component runtime's command surface spec
lists those made before it was delivered.

## Rust replacement without Python delegation (decision:rust-replacement)

- The replacement is a Rust `winter-workspace` component in the `winter-workspace` code repository, independently usable
  and invoked through the platform's `winter workspace` group. It does not forward unfinished commands to the Python CLI
  or require Python for first-party Workspace behavior; Platform's separate, temporary Python launch adapter under
  `decision:platform/singleton-launcher-succession` preserves existing workspaces without making Python part of the Rust
  component, and user-owned external programs remain the user's runtime choice.
- The replacement is one Rust binary, `winter-workspace`, in the `winter-workspace` code repository, invoked directly.
  It reads no `component.toml`, `.winterrc`, or launcher handoff metadata, never forwards a command to the Python CLI,
  and never executes Python for first-party behaviour; user-owned external programs remain the user's runtime choice.

## Git through its command line (decision:git-cli)

**Decider:** product owner and engineering

Workspace drives Git by running the `git` executable, never through a Git library. Every call goes through the program
port of [child-processes.md](./delivered/parallel-workspaces/repository-catalog/spec/child-processes.md). The reference
tool also runs `git` (GitPython starts the executable). Running it means the user's Git configuration, credential
helpers, SSH setup, hooks, and checkout filters apply as they do there, so behaviour follows the reference under
`decision:functional-parity`. Machine-readable output modes (`--porcelain`, `rev-parse`, `write-tree`) keep the parsing
narrow. libgit2 (`git2`) was set aside: it is a C library with its own reimplementation of Git, so behaviour can drift
from the executable's. gitoxide (`gix`) was set aside too: at 0.90 it has no checkout into an existing worktree, no
stash, and no `add -u` or `write-tree` over a chosen index, and its dirty check ignores untracked files. Revisit only
when a library covers every operation the specs name.

## Specs before slices (decision:requirements-first)

Full specs are written from the reference tool's observable behaviour before any implementation slice is cut. An area
whose behaviour is not yet settled keeps an owned open decision instead of a guessed contract.
