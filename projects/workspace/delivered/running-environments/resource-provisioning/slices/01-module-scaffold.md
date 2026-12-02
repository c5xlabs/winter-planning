---
name: module-scaffold
external: github:paul-gross/winter#432
code:
  - winter-workspace/crates/core/src/termination.rs::CommandError
  - winter-workspace/crates/core/src/termination.rs::ConfigError
---

# The provision module and its error vocabulary

Lands, in one change, the shared edits `context/architecture/changes.md` of `winter-workspace` requires first of work
built as parallel changes: the `provision` module and its submodule files, the request types every later slice builds
on, and the error types the commands end with. These are the Domain blocks of [commands.md](../spec/commands.md)
(`Stage`, `CHAIN`, `HandlerScope`, `Action`, `Handler`, `Request`, `CheckMode`, `ProvisionCommandError`, `TokenFault`)
and of [provision-declarations.md](../spec/provision-declarations.md) (`ProvisionEntryError`, `CommandField`,
`CommandFault`). `ConfigError::ProvisionEntry` holds the variants provision-declarations.md lists, which overtake the
pointer of
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md)
to extension-manifest.md, under `decision:workspace-provision-handlers`. Shaped by `engineering:typed-outcomes` and
`engineering:provision-plan-authority`, which gives preview and execution one `Request`.

## Change

- `lib.rs` declares `provision`; `provision.rs` declares the `pub(crate)` submodules `plan`, `execute`, `services`,
  `preview`, `teardown`, and `events`, each a file under `provision/`, so each later slice adds to its own file.
- `provision.rs` holds `Stage`, `CHAIN`, `HandlerScope`, `Action`, `Handler` with `label`, `Request`, and `CheckMode` of
  commands.md, Domain, with the string forms the spec gives each variant.
- `termination.rs` holds `ProvisionCommandError` and `TokenFault`, and `CommandError` gains `Provision`, exit 1, with
  the messages commands.md gives; no variant holds a rendered message.
- `termination.rs` holds `ProvisionEntryError`, `CommandField`, and `CommandFault`, and `ConfigError` gains
  `ProvisionEntry`, exit 1.
- The new types are `pub` and `lib.rs` re-exports them by name, each module's names on a `pub use` line of their own, as
  `context/architecture/changes.md`, A domain module and An error, require; `Action` and `CHAIN`, which lib.rs already
  exports from `bootstrap` and `nested`, are re-exported as `ProvisionAction` and `PROVISION_CHAIN`.
- `context/architecture/structure.md` gains the rows of `provision` and its six submodules and what each may call;
  `changes.md` gains the rows its tables require for each.
- Nothing constructs the new types yet; no command changes.

## Acceptance

- Unit tests of `ProvisionCommandError`: each variant renders the message commands.md, Domain, gives, `EnvMissing` with
  the env, the path, and the `winter ws init <env>` hint; `ServiceToken` names the label, the name when present, the
  token, and each `TokenFault`.
- Unit tests of `ProvisionEntryError`: each variant names the sub-target key, the index counted from 0 where it has one,
  and its field, fault, or value; `ProjectUnknown` lists the declared names.
- Unit tests: `Handler::label` is `project/<stage>[<scope>]`, so two unnamed handlers of one stage and scope share a
  label; `CHAIN` is dependency, resource, data.
- A unit test: `Termination::Command` holding `CommandError::Provision` and `Termination::Config` holding
  `ConfigError::ProvisionEntry` each exit 1.
- `cargo dev gate slice` exits 0.

## Out of scope

- Which code returns each error: `handler-declarations`, `plan-build`, and `provision-commands`.
- `ProvisionError`, `Provisioned`, and `provision::run` land with `provision-commands`, which calls them.
- `StrictAbort`, `StrictPhase`, `ProvisionTeardown`, and `ProvisionCause` of destroy.md land with
  `destroy-provision-phase`, the behaviour that first returns them.
