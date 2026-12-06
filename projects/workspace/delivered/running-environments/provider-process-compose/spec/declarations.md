# Declarations

The process-compose provider's declaration file, `<root>/.winter/config/service-process-compose/config.toml`, and where
it differs from the shared `[[service]]` vocabulary of
[service-declarations.md](../../../../delivered/running-environments/provider-tmux/spec/service-declarations.md), which
owns the schema, the `command` alias, and the Derived values (port expression, cwd inside scope, `${NAME}` reference).
Activation by the file's existence and the refusal of the old `winter-service-process-compose` layout are
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Activation. Reference locations are paths under `src/process_compose_orchestrator/` of the
`winter-service-process-compose` repository at `7e80304`, which this epic's leaves cite as the reference; `workflow/`
and `hooks/` paths are from its root. Message wording is the binary's own (`decision:functional-parity`); file content
both TOML libraries accept means the same declarations (`decision:toml-parity`).

Registered deviations, under `decision:builtin-service-providers`: services contributed through
`WINTER_SERVICE_MANIFEST` are not merged into `up` (`modules/manifest/manifest_loader.py:30-51`,
`modules/manifest/internal/toml_ext_manifest_reader.py`), and `WINTER_EXT_CONFIG_DIR` does not relocate the directory
(`cli.py:31-37`).

## Domain

```rust
// crates/core/src/services/process_compose/declarations.rs — product:process-compose-feature-limits,
// engineering:process-compose-native-control
// Shares Health, HealthKind, Startup, Port, and DeclScope with services/declarations.rs (service-declarations.md);
// adds Restart and drops the tmux-only fields.
pub(crate) struct PcDeclarations {
    pub services: Vec<PcService>,            // scope = "project", declaration order
    pub workspace_services: Vec<PcService>,  // scope = "workspace", declaration order
}

pub(crate) struct PcService {
    pub name: String,
    pub cmd: String,                         // never blank: a blank cmd is refused at load
    pub cwd: Option<String>,                 // one leading "./" removed at load
    pub env: Vec<(String, String)>,          // [service.env], table order
    pub port: Option<Port>,
    pub health: Option<Health>,              // kind is Url or Cmd only
    pub depends_on: Vec<String>,             // bare same-scope names; "workspace/<name>" already reduced to <name>
    pub startup: Option<Startup>,
    pub restart: Option<Restart>,
}

pub(crate) struct Restart {
    pub policy: RestartPolicy,
    pub backoff_seconds: Option<f64>,
    pub max_restarts: Option<i64>,
}
pub(crate) enum RestartPolicy { No, OnFailure, Always }   // "no" | "on_failure" | "always"

// Reads config.toml only, builds PcDeclarations (Load faults), then validates it (Violations). Starts no process.
// Called with call.files by declared, up, status, logs, and a pattern down or restart; a whole-scope down reads no
// declaration (lifecycle-and-recovery.md, Selection). Its one warning, the `command` alias's (Load faults, 2b), is
// written through `diagnostics`, the call's.
pub(crate) fn load(files: &dyn ReadFiles, root: &Path, diagnostics: &mut Diagnostics<'_>)
    -> Result<PcDeclarations, PcDeclarationError>;
```

```rust
// crates/core/src/services/process_compose/declarations.rs — a ProviderFailure with exit 1 at every action
#[derive(Debug, thiserror::Error)]
pub(crate) enum PcDeclarationError {
    Missing { path: PathBuf },                 // config.toml absent when read (a race with Activation)
    Read { path: PathBuf, cause: String },
    NotUtf8 { path: PathBuf },
    Toml { path: PathBuf, cause: String },
    Fault(PcFault),                            // the first in check order
    Invalid(Vec<PcViolation>),                 // every violation, in check order; one message lists them all
}

pub(crate) enum PcFault {
    ServiceNotArray { found: ValueType },
    EntryNotTable { index: usize, found: ValueType },        // index counts [[service]] from 0
    NameMissing { index: usize },                            // absent, "", or another falsy value
    NameType { index: usize, found: ValueType },
    ScopeValue { name: String, value: ConfigValue },         // not "project" or "workspace"
    FieldType { name: String, field: PcField, found: ValueType },
    InteractiveRefused { name: String },                     // cmd absent or blank: names the tmux provider
    HealthUnsupported { name: String, kind: &'static str },  // "log" or "uptime"
    HealthTypeValue { name: String, value: String },         // any other string
    EnvValue { name: String, key: String, found: ValueType },
    DependsOnItem { name: String, item: usize, found: ValueType },
    CrossScopeDependsOn { name: String, item: String },      // holds "/" and is not the own-scope spelling
    RestartPolicyValue { name: String, value: String },
}
pub(crate) enum PcField {
    Cmd, Cwd, Env, Port, Health, HealthType, HealthTarget, HealthTimeout, DependsOn,
    Startup, StartupRetries, StartupRetryDelay, Restart, RestartPolicy, RestartBackoff, RestartMax,
}

pub(crate) enum PcViolation {
    DuplicateName { name: String },
    CwdOutside { scope: DeclScope, name: String, value: String },     // absolute, or escapes the scope root
    PortExpression { scope: DeclScope, name: String, value: String },
    PortRange { scope: DeclScope, name: String, value: i64 },         // not 1..=65535
    HealthTimeout { scope: DeclScope, name: String, value: f64 },     // <= 0
    StartupNegative { scope: DeclScope, name: String },               // retries < 0 or retry_delay < 0
    RestartMaxNegative { scope: DeclScope, name: String, value: i64 },
    RestartBackoffNegative { scope: DeclScope, name: String, value: f64 },
    EnvKey { scope: DeclScope, name: String, key: String },          // not a shell name
    DependsOnSelf { scope: DeclScope, name: String },
    DependsOnUnknown { scope: DeclScope, name: String, dep: String },
    DependsOnCycle { scope: DeclScope, path: Vec<String> },           // first node repeated at the end
}
```

`ConfigValue`, `ValueType`, and `ReadFiles` are those of
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md)
and [lock-and-state.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/lock-and-state.md).
`load` reads through `Invocation.files` and writes through `Invocation.diagnostics`
([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain).

Whichever of `epic:running-environments/provider-tmux` and `epic:running-environments/provider-process-compose` builds
its loader first adds `crates/core/src/services/declarations.rs` whole in that loader's change: the shared Domain block
of service-declarations.md, every item `pub` and re-exported by name from `lib.rs` with the prefix `decl_` for a
function and `Decl` for a type, the acceptance list service-declarations.md gives for the module, and one row of
`context/architecture/structure.md`; the other epic uses the module and its tests unchanged.

This provider reads the `command` alias rule, the port expression, cwd inside scope, and the `${NAME}` reference.
`PcService` is `pub(crate)`. Neither epic changes a shared definition for its own provider: a difference this provider
needs is stated in this leaf and held in `process_compose/declarations.rs`.

## Data

### Differences from the shared schema

Top level: only `[[service]]` is read. `session_prefix`, `env_file`, `layout_hook`, `workspace_layout_hook`, `[logs]`,
and every other key are ignored whatever their type (`modules/manifest/internal/toml_manifest_reader.py:49-60`).

| Key of `[[service]]` | Shared schema                     | Here                                                                                            |
| -------------------- | --------------------------------- | ----------------------------------------------------------------------------------------------- |
| `target`             | required pane address             | accepted and ignored, whatever its type                                                         |
| `log`                | `file` \| `pane` \| `memory`      | accepted and ignored, whatever its type                                                         |
| `cmd`                | `""` declares an interactive pane | required; absent or blank after trimming white space -> `InteractiveRefused`                    |
| `command`            | deprecated alias                  | the same alias rule                                                                             |
| `scope`              | `project` \| `workspace`          | the same                                                                                        |
| `cwd`                | relative to the scope root        | the same; outside the scope root is a fatal violation                                           |
| `port`               | integer or expression             | the same types; an integer outside 1..=65535 is a fatal violation                               |
| `depends_on`         | patterns, cross-scope allowed     | bare same-scope names; `workspace/<name>` only on a workspace service; any other `/` is refused |
| `[service.env]`      | additive, NAME-checked            | values must be strings; a key that is not a NAME is `EnvKey`; values exported with `$` live     |
| `[service.health]`   | `url`, `cmd`, `log`, `uptime`     | `url` and `cmd`; `log` and `uptime` -> `HealthUnsupported`                                      |
| `health.timeout`     | absent means 5 s                  | absent means the supervisor's default (supervisor-config.md, Readiness probe)                   |
| `[service.startup]`  | startup retry policy              | read; rendered only without `[service.restart]` (supervisor-config.md, Restart precedence)      |
| `[service.restart]`  | —                                 | native to this provider; the tmux provider ignores it                                           |
| any other key        | ignored                           | ignored                                                                                         |

| `[service.restart]` key | Type                             | Default  | Rule                                                |
| ----------------------- | -------------------------------- | -------- | --------------------------------------------------- |
| `policy`                | `no` \| `on_failure` \| `always` | required | absent or not a string -> `FieldType RestartPolicy` |
| `backoff_seconds`       | integer or float, seconds        | absent   | `>= 0`                                              |
| `max_restarts`          | integer                          | absent   | `>= 0`                                              |

No `config.local.toml` overlay is read: the reference reads `config.toml` alone
(`modules/manifest/internal/toml_manifest_reader.py:35-47`). A `.local.` file beside it is ignored.

## Interfaces

### Load faults

```text
# reference: modules/manifest/internal/toml_manifest_reader.py:35-243; the first fault in this order is reported
read        <root>/.winter/config/service-process-compose/config.toml
              absent -> Missing; unreadable -> Read; not UTF-8 -> NotUtf8; not TOML -> Toml
1  service  present and not an array                         -> ServiceNotArray
2  per entry, in order:
   a  not a table                                            -> EntryNotTable
   b  alias  `command` alone -> renamed `cmd`, one warning naming the service (or "<unknown>"); both -> `command`
             dropped, no warning                              (service-declarations.md, Overlay merge, alias)
   c  name   absent, "", or another falsy value              -> NameMissing
             not a string                                    -> NameType
   d  scope  absent -> "project"; not "project"/"workspace"  -> ScopeValue
   e  cmd    not a string                                    -> FieldType Cmd
             absent, or blank after trimming                 -> InteractiveRefused
   f  cwd    not a string                                    -> FieldType Cwd
   g  env    not a table                                     -> FieldType Env
             a value not a string                            -> EnvValue
   h  port   a boolean, or neither integer nor string        -> FieldType Port
   i  health not a table                                     -> FieldType Health
             type not a string                               -> FieldType HealthType
             target not a string                             -> FieldType HealthTarget
             type "log" or "uptime"                          -> HealthUnsupported
             type any other value but "url", "cmd"           -> HealthTypeValue
             timeout present and a boolean or not a number   -> FieldType HealthTimeout
   j  depends_on not an array                                -> FieldType DependsOn
             an item not a string                            -> DependsOnItem
             an item holding "/": "workspace/<x>", x non-empty, on a workspace service -> <x>
                                  any other                  -> CrossScopeDependsOn
   k  startup not a table                                    -> FieldType Startup
             retries present and not an integer (booleans included) -> FieldType StartupRetries
             retry_delay present and a boolean or not a number      -> FieldType StartupRetryDelay
   l  restart not a table                                    -> FieldType Restart
             policy absent or not a string                   -> FieldType RestartPolicy
             policy not no, on_failure, always               -> RestartPolicyValue
             backoff_seconds present and a boolean or not a number  -> FieldType RestartBackoff
             max_restarts present and not an integer         -> FieldType RestartMax
then        entries are partitioned by scope, each list in declaration order; then Violations
```

`NameMissing` for a falsy non-string `name` (`0`, `false`) and `NameType` for a truthy one keep the reference's
`not name` test (`modules/manifest/internal/toml_manifest_reader.py:78-82`).

```text
# product:process-compose-feature-limits, decision:running-environments/provider-process-compose/portable-declarations
# The three refusals below are the reference's, kept by the decision.
InteractiveRefused     message names this provider and says to give the service a command or leave it to tmux
HealthUnsupported      message names the probe type and says to use url or cmd
CrossScopeDependsOn    message names the item and says to reference a same-scope service by bare name
```

### Violations

```text
# reference: modules/manifest/validator.py:18-98; every violation is collected, and any one fails the load
1  names       both lists as one sequence, project first: a name seen before -> DuplicateName, once per repeat
then per list, project first, then workspace:
2  values      per service, in order:
                 cwd absolute, or its lexical normal form ".." or beginning "../"  -> CwdOutside
                 port a string that is not a port expression                      -> PortExpression
                 port an integer outside 1..=65535                                -> PortRange
                 health.timeout present and <= 0                                  -> HealthTimeout
                 startup.retries < 0 or startup.retry_delay < 0                   -> StartupNegative
                 restart.max_restarts < 0                                         -> RestartMaxNegative
                 restart.backoff_seconds < 0                                      -> RestartBackoffNegative
                 each [service.env] key, in order, not [A-Za-z_][A-Za-z0-9_]*       -> EnvKey
                   registered deviation, decision:running-environments/provider-process-compose/
                   portable-declarations: the tmux provider's check (service-declarations.md, Violations, row 9);
                   the reference exported any key, quoted, and the shell failed it at launch
3  depends_on  per service, per item: itself -> DependsOnSelf; not a name of this list -> DependsOnUnknown
               the remaining edges -> the first cycle of a depth-first walk in declaration order -> DependsOnCycle,
               at most one per list
```

A violation fails every action that loads: the reference's validator returns violations as data and its loader raises on
any (`modules/manifest/manifest_loader.py:30-35`), unlike the tmux provider, whose violations are doctor findings.

### Declared services

```text
# product:process-compose-instances; reference: modules/manifest/catalog_service.py:20-40, cli.py:46-60
declared(call)   load(call.files, root, call.diagnostics)
                   -> Ok(workspace_services as Declared { scope: Workspace },
                         then services as Declared { scope: Env }), each in declaration order
                 Err(e) -> ProviderFailure { exit: 1, message: e }; provider-contract.md, Ownership and
                 `service catalog`, report it
                 no process is started and no file is written
```

```text
# registered deviation, decision:running-environments/provider-process-compose/reference-corrections
# (product:service-declaration-continuity,
# product:process-compose-feature-limits); reference: modules/manifest/catalog_service.py:20-40
reference   `catalog` ran the reader alone: a reader fault (Load faults) answered {"services": []}, while a file with
            only Violations still listed its names; `describe` ran the validator too and failed on any
here        one `declared` for both, which validates: a file with only Violations fails `declared`, so
            `service catalog` leaves the provider out with provider-contract.md's warning instead of listing its
            names, and ownership routing treats it as owning nothing
contract    provider-contract.md, Domain: `declared` fails when the configuration "cannot be read, or is invalid as
            the provider's epic states"; invalid here is a Load fault or any Violation
```
