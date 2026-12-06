---
name: declaration-loader
external: github:paul-gross/winter#482
depends-on:
  - provider-scaffold
---

# The declaration loader, its checks, and `declared`

Adds `load` of [declarations.md](../spec/declarations.md), with its Domain types, the Differences from the shared
schema, the Load faults in their check order, and the Violations, and wires `declared` (Declared services) to it. When
`epic:running-environments/provider-tmux` has not yet built its declarations, this slice adds
`crates/core/src/services/declarations.rs`, as declarations.md, Domain, gives that module's ownership. Delivers the
refusal and non-applicable-field bullets of `product:process-compose-feature-limits`, the working-directory, port, and
alias part of `product:process-compose-launch`, and the declared-services part of
`product:service-declaration-continuity`, under
`decision:running-environments/provider-process-compose/portable-declarations`, whose `[service.env]` key check is a
registered deviation, and `decision:running-environments/provider-process-compose/reference-corrections`, which
registers that `declared` validates.

## Change

- When absent, `services/declarations.rs` is added whole, as declarations.md, Domain, gives the rule: the shared Domain
  block of
  [service-declarations.md](../../../../delivered/running-environments/provider-tmux/spec/service-declarations.md),
  every item `pub` and re-exported from `lib.rs` with the `decl_` prefix for a function and `Decl` for a type, so an
  item this provider never calls, such as the uptime duration or the launch directory, stays live; the module's tests
  are the acceptance list service-declarations.md gives for it; and `context/architecture/structure.md` gains the row
  that service-declarations.md, Shared module, gives, exactly as written there. When present, the module and its tests
  are used unchanged.
- `process_compose/declarations.rs` holds `PcDeclarations`, `PcService`, `Restart`, `PcDeclarationError`, `PcFault`,
  `PcField`, and `PcViolation`, each `pub(crate)`, with only the fields this slice's checks read: `PcService` has no
  `cmd` and `Restart` no `policy` yet. Both are checked under Load faults and then dropped; `fresh-start`, their first
  reader, stores them with `RestartPolicy` (instances.md, System, Visibility).
- `load(files, root, diagnostics)` reads `config.toml` alone; a `.local.` file beside it is not read. Absent,
  unreadable, non-UTF-8, and invalid TOML are `Missing`, `Read`, `NotUtf8`, and `Toml`.
- Only `[[service]]` is read at the top level; every other key is ignored whatever its type. `target` and `log` of an
  entry are accepted and ignored whatever their type.
- The Load faults run in the order of declarations.md, Load faults, and the first is `PcDeclarationError::Fault`. A
  blank or absent `cmd` is `InteractiveRefused`, a `log` or `uptime` probe `HealthUnsupported`, and a `depends_on` item
  holding `/` other than `workspace/<x>` on a workspace service `CrossScopeDependsOn`, each with the refusal wording of
  Load faults; `workspace/<x>` is reduced to `<x>`. One leading `./` is removed from `cwd`. `command` alone is renamed
  `cmd` by the shared alias rule, with one warning through `diagnostics` naming the service; with both, `command` is
  dropped.
- The entries are partitioned by scope in declaration order, then the Violations run in their order over both lists. Any
  violation is `PcDeclarationError::Invalid` with every violation in check order.
- `declared` answers the workspace services as `DeclaredScope::Workspace`, then the project services as
  `DeclaredScope::Env`, each in declaration order; any `PcDeclarationError` is `ProviderFailure { exit: 1 }` with its
  message. It starts no process and writes no file.

## Acceptance

- Unit tests over `MemoryFiles`, one per Load fault row, each naming the service or index the row names, with the first
  fault in check order winning when two entries are faulty; the three refusals carry their wording.
- Unit tests: `name = 0` and `name = false` are `NameMissing`; `name = 1` is `NameType`; `retries = true` is
  `FieldType StartupRetries`; `target = 5` and `log = "memory"` load; a `config.local.toml` beside the file changes
  nothing; `command = "x"` alone loads with one warning, `command = ""` alone is `InteractiveRefused`, and both
  `command` and `cmd` load with no warning.
- Unit tests, one per Violation row: a file with two violations reports both in check order; a cycle `a -> b -> a`
  reports `[a, b, a]`; an env key `A-B` is `EnvKey`.
- A unit test: a workspace service with `depends_on = ["workspace/db"]` loads with `db`, and a project service with the
  same item is `CrossScopeDependsOn`.
- Unit tests through `ServiceProvider`: `declared` lists workspace services first; a file with only a Violation fails
  `declared` with exit 1.
- When this slice adds `services/declarations.rs`, the module passes the acceptance list service-declarations.md gives
  for it.
- `cargo dev gate slice` exits 0.
