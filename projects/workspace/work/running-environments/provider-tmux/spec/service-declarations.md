# Service declarations

The `[[service]]` declaration vocabulary of the built-in providers, and the tmux provider's loader for
`<root>/.winter/config/service-tmux/config.toml` with its `config.local.toml` overlay. This leaf is the one definition
of the keys. What is shared is the vocabulary, the types `Health`, `HealthKind`, `Startup`, `Port`, and `DeclScope`, the
Data tables, the `command` alias rule (Overlay merge, alias), and the Derived values. `load`, the overlay merge,
`DeclarationError`, the Load faults, and `validate` are the tmux provider's own; the process-compose provider has its
own loader, without an overlay, in its spec. The shared module's rule, worded the same in both epics' specs, is Shared
module, below. Activation by the file's existence, and the refusal of the old `winter-service-<backend>` layout, are
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Activation. Reference locations are paths under `src/` of the `winter-service-tmux` repository at `30b8ce1`. Message
wording is the binary's own (`decision:functional-parity`); file content both TOML libraries accept means the same
declarations (`decision:toml-parity`).

Registered deviation, under `decision:builtin-service-providers`: extension-contributed services, which the reference
merges from `WINTER_SERVICE_MANIFEST` (`service_manifest/modules/manifest/ext_reader.py`), are not read.
`WINTER_EXT_CONFIG_DIR` does not relocate the directory (`service_manifest/cli.py:55-64`).

## Domain

```rust
// crates/core/src/services/tmux/declarations.rs — tmux's own; engineering:tmux-native-workflow
pub(crate) struct Declarations {
    pub session_prefix: Option<String>,        // tmux: overrides Invocation.service_prefix (sessions-and-launch.md)
    pub env_file: Option<String>,              // relative to the scope root; "" reads as absent
    pub layout_hook: Option<String>,           // relative to the declaration directory; "" reads as absent
    pub workspace_layout_hook: Option<String>, // same
    pub logs: LogConfig,                       // always present, defaulted per key
    pub services: Vec<ServiceDecl>,            // scope = "project", declaration order of the merged list
    pub workspace_services: Vec<ServiceDecl>,  // scope = "workspace", same order
}

pub(crate) struct LogConfig {
    pub rotate_size_bytes: i64,   // default 10_485_760
    pub max_rotations: i64,       // default 5
    pub retention_seconds: i64,   // default 604_800
}

pub(crate) struct ServiceDecl {
    pub name: String,
    pub target: PaneTarget,
    pub cmd: String,                     // "" declares an interactive service
    pub log: LogMode,                    // default File
    pub health: Option<Health>,
    pub startup: Option<Startup>,
    pub port: Option<Port>,
    pub cwd: Option<String>,             // one leading "./" removed at load; not otherwise normalized
    pub depends_on: Vec<String>,         // patterns as declared
    pub env: Vec<(String, String)>,      // [service.env], declaration order after the overlay merge
}

pub(crate) struct PaneTarget { pub window: i64, pub pane: i64 }   // written "<window>.<pane>" in decimal
pub(crate) enum LogMode { File, Pane }                             // "file" | "pane"; "memory" is a fault

// crates/core/src/services/declarations.rs (Shared module) — the shared vocabulary types, with the `command` alias rule (Overlay
// merge, alias) and every Derived value but `captured`, which reads tmux's LogMode, as functions of the values they
// read. Health is reached as declarations::Health beside provider.rs's status enum Health; neither module imports the
// other's by its bare name.
pub struct Health { pub kind: HealthKind, pub target: String, pub timeout: Option<f64> }
pub enum HealthKind { Url, Cmd, Log, Uptime }               // "url" | "cmd" | "log" | "uptime"
pub struct Startup { pub retries: i64, pub retry_delay: f64 }   // defaults 0 and 2.0, per key
pub enum Port { Literal(i64), Expression(String) }          // Expression kept as declared

pub enum DeclScope { Project, Workspace }

// tmux only. Reads <root>/.winter/config/service-tmux/{config.toml,config.local.toml} through `files`
// (Invocation.files), merges them (Overlay merge), and builds Declarations (Load faults). Reads nothing else and
// starts no process. Every tmux action calls it once, `declared` and `doctor` included. Its warnings, the `command`
// alias's (Overlay merge) and `session_prefix`'s (Load faults), are written through `diagnostics`, the call's.
pub(crate) fn load(files: &dyn ReadFiles, root: &Path, diagnostics: &mut Diagnostics<'_>)
    -> Result<Declarations, DeclarationError>;
// Semantic checks over loaded declarations (Violations). Pure. `env_file` is the static parse of the env file when
// the caller found one (Env file, static parse), else None.
pub(crate) fn validate(decls: &Declarations, env_file: Option<&[(String, String)]>) -> Vec<Violation>;
```

```rust
// crates/core/src/services/tmux/declarations.rs — the one error of `load`; a ProviderFailure with exit 1 at every action
#[derive(Debug, thiserror::Error)]
pub(crate) enum DeclarationError {
    Missing { path: PathBuf },                       // config.toml absent when read
    Read { path: PathBuf, cause: String },           // either file; the operating system's message
    NotUtf8 { path: PathBuf },                       // either file
    Toml { path: PathBuf, cause: String },           // either file; the TOML library's message
    Fault(DeclarationFault),                         // the merged document; the first fault in check order
}

pub(crate) enum DeclarationFault {
    SessionPrefix { found: ConfigValue },                          // declared, and not a non-empty string
    TopLevelType { key: &'static str, found: ValueType },          // env_file, layout_hook, workspace_layout_hook,
                                                                   // logs, service
    EntryNotTable { index: usize, found: ValueType },              // index counts the merged list from 0
    NameMissing { index: usize },
    NameType { index: usize, found: ValueType },
    TargetMissing { name: String },
    TargetType { name: String, found: ValueType },
    TargetMalformed { name: String, value: String, why: TargetWhy },
    FieldType { name: String, field: Field, found: ValueType },
    LogValue { name: String, value: String },                      // not file or pane
    LogMemory { name: String },                                    // "memory": refused, decision:running-environments/provider-tmux/log-mode-support
    HealthTypeValue { name: String, value: String },               // not one of url, cmd, log, uptime
    ScopeValue { name: String, value: ConfigValue },               // not "project" or "workspace"
    DependsOnItem { name: String, item: usize, found: ValueType },
    EnvValue { name: String, key: String, found: ValueType },
    LogsKey { key: &'static str, found: ValueType },               // rotate_size_bytes, max_rotations, retention_seconds
}
pub(crate) enum TargetWhy { NotTwoParts, NotIntegers }
pub(crate) enum Field {
    Cmd, Log, Health, HealthType, HealthTarget, HealthTimeout, Startup, StartupRetries, StartupRetryDelay,
    Port, Cwd, DependsOn, Env,
}
```

`ConfigValue` and `ValueType` are those of
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md),
Domain; `ReadFiles` is that of
[repository-layout.md](../../../../delivered/parallel-workspaces/component-runtime/spec/repository-layout.md);
`Diagnostics` is that of `crates/core/src/diagnostics.rs`, which `Invocation.diagnostics` carries
([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain).

## Shared module

Rule: Whichever of `epic:running-environments/provider-tmux` and `epic:running-environments/provider-process-compose`
builds its loader first adds `crates/core/src/services/declarations.rs` whole in that loader's change: the shared Domain
block of service-declarations.md, every item `pub` and re-exported by name from `lib.rs` with the prefix `decl_` for a
function and `Decl` for a type, the acceptance list service-declarations.md gives for the module, and one row of
`context/architecture/structure.md`; the other epic uses the module and its tests unchanged.

The re-exported names are `DeclHealth`, `DeclHealthKind`, `DeclStartup`, `DeclPort`, and `DeclScope`, whose name already
carries the prefix, for the types, and `decl_<name>` for each function of the alias rule and the Derived values.

The Shared module row, the `context/architecture/structure.md` row both epics add, reads exactly:

| Module                  | Holds                                                                                                                                                                                                                 |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `services/declarations` | The `[[service]]` vocabulary the built-in providers share: its five types, the `command` alias rule, and the Derived values but `captured`; pure, it may call `diagnostics` and `services/provider`, and nothing else |

Acceptance, the unit tests of the module that the first builder adds:

- The alias rule: `command` alone becomes `cmd` with one warning naming the service; without a string `name` the warning
  names `<unknown>`; with both keys `command` is dropped and nothing is warned; with neither the entry is unchanged.
- The port expression: `WINTER_PORT_BASE + 3`, the same with no spaces, and the same with a leading and a trailing space
  give offset 3; `WINTER_PORT_BASE - 3`, `3 + WINTER_PORT_BASE`, and `WINTER_PORT_BASE + x` are not one.
- The uptime duration: `30s`, `2m`, `1h`, and `1d` give 30, 120, 3600, and 86400 seconds; `1.5m`, `10`, `1w`, and the
  empty text are not one.
- `cwd` inside scope: `api`, `a/./b`, and `a/../b` are inside; `/srv`, `..`, `../x`, and `a/../../x` are not.
- The launch directory: `cwd = "api"` in feature scope `alpha` gives `<root>/alpha/api`; an absent or empty `cwd` gives
  the scope root; the workspace scope's root is `<root>`.
- References: `${A}` and `${_b1}` are references; `$A` is none; `${1A}`, `${}`, and `${A` are each one malformed
  reference running to the next `}` or the end.
- `DeclScope::Project` maps to `DeclaredScope::Env`, and `DeclScope::Workspace` to `DeclaredScope::Workspace`.

## Data

### Top-level keys

| Key                     | Type             | Default  | Merge (overlay) | Rule                                                                   |
| ----------------------- | ---------------- | -------- | --------------- | ---------------------------------------------------------------------- |
| `session_prefix`        | non-empty string | absent   | replaced        | deprecated tmux session-name prefix override                           |
| `env_file`              | string           | absent   | replaced        | relative to the scope root; `""` is absent                             |
| `layout_hook`           | string           | absent   | replaced        | feature-scope hook, relative to the declaration directory; `""` absent |
| `workspace_layout_hook` | string           | absent   | replaced        | workspace-scope hook, same base; `""` absent                           |
| `[logs]`                | table            | all keys | merged per key  | Logs table                                                             |
| `[[service]]`           | array of tables  | empty    | keyed by `name` | Service entry                                                          |
| `[[status.url]]`        | any              | —        | ignored         | read by nothing (`reader.py:52,162`)                                   |
| any other key           | any              | —        | not copied      | ignored, never a fault: the reference has no closed key set            |

### Logs table

| Key                 | Type    | Default    |
| ------------------- | ------- | ---------- |
| `rotate_size_bytes` | integer | `10485760` |
| `max_rotations`     | integer | `5`        |
| `retention_seconds` | integer | `604800`   |

`max_rotations = 0` disables rotation and `retention_seconds = 0` disables pruning
(`decision:running-environments/provider-tmux/log-mode-support`; observation-and-logs.md, Capture writer and Retention).
Unknown keys of `[logs]` are ignored. Their meaning is [observation-and-logs.md](./observation-and-logs.md), Capture
writer and Retention.

### Service entry

One `[[service]]` table per service, of either scope. Unknown keys are ignored.

| Key          | Type                          | Default     | Meaning                                                            |
| ------------ | ----------------------------- | ----------- | ------------------------------------------------------------------ |
| `name`       | non-empty string              | required    | the service name; one namespace across both scopes (Violations)    |
| `target`     | string `"<window>.<pane>"`    | required    | the tmux pane address in the scope's session                       |
| `cmd`        | string                        | `""`        | the shell command typed into the pane; `""` is an interactive pane |
| `command`    | string                        | —           | deprecated alias of `cmd` (Overlay merge, alias)                   |
| `log`        | `"file"` \| `"pane"`          | `"file"`    | log capture mode; `"memory"` is refused                            |
| `scope`      | `"project"` \| `"workspace"`  | `"project"` | `project`: one service per feature env; `workspace`: one singleton |
| `cwd`        | string                        | absent      | working directory relative to the scope root                       |
| `port`       | integer, or string expression | absent      | the declared port (Port expression)                                |
| `depends_on` | array of string               | `[]`        | patterns this service waits for at `up`                            |
| `[env]`      | table of string               | `{}`        | `[service.env]`: additive variables exported in the pane           |
| `[health]`   | table                         | absent      | `[service.health]`: readiness probe                                |
| `[startup]`  | table                         | absent      | `[service.startup]`: startup retry policy                          |

| `[service.health]` key | Type                                        | Default  | Rule                                   |
| ---------------------- | ------------------------------------------- | -------- | -------------------------------------- |
| `type`                 | `"url"` \| `"cmd"` \| `"log"` \| `"uptime"` | required |                                        |
| `target`               | string                                      | required | URL, shell command, regex, or duration |
| `timeout`              | integer or float, seconds                   | absent   | absent means 5 s for `url` and `cmd`   |

| `[service.startup]` key | Type                      | Default |
| ----------------------- | ------------------------- | ------- |
| `retries`               | integer                   | `0`     |
| `retry_delay`           | integer or float, seconds | `2.0`   |

`DeclScope` maps to the provider contract's `DeclaredScope`: `Project` is `Env`, `Workspace` is `Workspace`.

## Interfaces

### Overlay merge

```text
# reference: service_manifest/modules/manifest/reader.py:62-193
files       committed  <dir>/config.toml        required; absent -> DeclarationError::Missing
            overlay    <dir>/config.local.toml  optional; absent or an empty document -> the committed document as is
            <dir> = <root>/.winter/config/service-tmux; both read with files.read, Ok(None) being absent
            each file: read whole -> Read; not UTF-8 -> NotUtf8; parse -> Toml; the committed file first
alias       shared by every loader of this vocabulary: every [[service]] entry of both documents is normalized before the merge:
              `command` alone   -> renamed to `cmd`; one warning on stderr naming the service (or "<unknown>"),
                                   saying `command` is deprecated and to rename it
              `cmd` and `command` -> `command` dropped, no warning
            so an overlay `command` replaces a committed `cmd`, and the reverse
merge, the overlay present, on the committed document:
  session_prefix, env_file, layout_hook, workspace_layout_hook
              present in the overlay -> the overlay's value, whatever its type
  logs        both tables -> the committed table with each overlay key replacing its value
              otherwise   -> the overlay's value replaces the committed one when the overlay has the key
  service     both arrays -> keyed merge below; otherwise the overlay's value replaces the committed one
  any other overlay key   -> not copied (it is ignored either way)
keyed merge of service lists
  index       every committed entry that is a table with a string `name` is indexed by that name; a later
              committed entry of the same name takes the index
  each overlay entry, in overlay order:
    a table whose string `name` is indexed
              -> replaces the indexed entry in place: the committed keys, each overlay key replacing its value;
                 `env` when both are tables is merged per key (an overlay key replaces the committed value in its
                 place; new keys append in overlay order); `health` and `startup` are replaced whole
    otherwise -> appended; a string `name` is then indexed, so a later overlay entry of that name merges into it
  `scope` is an ordinary key of the entry: an overlay entry without it keeps the committed scope
the merged document is then built under Load faults; a fault names the merged entry, never the file it came from
```

### Load faults

```text
# reference: service_manifest/modules/manifest/reader.py:246-461; the first fault in this order is reported
1  session_prefix     present and not a non-empty string                  -> SessionPrefix
                      present and valid -> one warning on stderr: deprecated, set service_prefix instead
                      (decision:running-environments/provider-tmux/session-reconciliation)
2  env_file, layout_hook, workspace_layout_hook, each present and not a string
                                                                          -> TopLevelType
3  service            present and not an array                            -> TopLevelType
4  per entry, in merged order (index from 0):
   a  not a table                                        -> EntryNotTable
   b  name     absent or ""                              -> NameMissing
               not a string                              -> NameType
   c  target   absent                                    -> TargetMissing
               not a string                              -> TargetType
               not two parts at "."                      -> TargetMalformed NotTwoParts
               a part, white space trimmed, not [+-]?[0-9]+ in i64
                                                         -> TargetMalformed NotIntegers
   d  cmd      present and not a string                  -> FieldType Cmd
   e  log      present and not a string                              -> FieldType Log
               "memory"                                  -> LogMemory
               not file or pane                          -> LogValue
               registered deviation, decision:running-environments/provider-tmux/log-mode-support: the reference accepted memory and
               captured nothing (model.py:48-66)
   f  health   present and not a table                               -> FieldType Health
               type not a string                         -> FieldType HealthType
               target not a string                       -> FieldType HealthTarget
               timeout present and not integer or float  -> FieldType HealthTimeout
               type not url, cmd, log, uptime            -> HealthTypeValue
   g  startup  present and not a table                               -> FieldType Startup
               retries present and not an integer        -> FieldType StartupRetries
               retry_delay present and not integer or float
                                                         -> FieldType StartupRetryDelay
   h  scope    present and not "project" or "workspace"              -> ScopeValue
   i  port     present and not an integer or a string                -> FieldType Port
   j  cwd      present and not a string                  -> FieldType Cwd
   k  depends_on present and not an array                            -> FieldType DependsOn
               an item not a string                      -> DependsOnItem
   l  env      present and not a table                               -> FieldType Env
               a value not a string                      -> EnvValue
5  logs               present and not a table                             -> TopLevelType
                      a known key present and not an integer              -> LogsKey, keys in table order
then  services are partitioned by scope, each list keeping merged order; nothing else is checked at load
```

A boolean is never an integer or a float here: `retries = true`, `timeout = true`, and a boolean `[logs]` value are
`FieldType`/`LogsKey` faults, where the reference's `isinstance(x, int)` accepted them as `1`. A non-string `env_file`
or hook, a non-table `[logs]` or entry, a non-UTF-8 file, and an underscore digit form in `target` (`"1_0.0"`) are
faults here; the reference raised an uncaught Python exception or accepted Python's `int()` spelling. Each is an
artifact of Python under `decision:functional-parity`.

### Derived values

```text
# reference: service_manifest/modules/manifest/model.py:9-45; validator.py:291-302
interactive (launch)   cmd == ""                    the pane gets its sources and banner and no command
interactive (checks)   cmd.trim() == ""             what Violations call an interactive service
captured               not interactive (launch) and log == File
port expression        ^\s*WINTER_PORT_BASE\s*\+\s*([0-9]+)\s*$  -> the offset, an i64; anything else is not one
uptime duration        trimmed, ^([0-9]+)([smhd])$ -> N × 1, 60, 3600, 86400 seconds; anything else is not one
cwd inside scope       not starting "/", and its lexical normal form (`.` dropped, `x/..` folded) is neither ".."
                       nor begins "../"
launch directory       <scope root>/<cwd> when cwd is present and not "", else <scope root>
                       scope root: <root>/<env> for a feature scope, <root> for the workspace scope
reference              "${" NAME "}" with NAME = [A-Za-z_][A-Za-z0-9_]*; bare $NAME is not a reference
malformed reference    each "${" not starting a reference, up to and including the next "}" or to the end
```

### Violations

`validate` returns every violation, in this order. A scope pass runs the project list, then the workspace list, unless
the row says otherwise. Violations do not fail `load`: `winter doctor` reports them
([diagnostics.md](./diagnostics.md)), and only the rows marked *launch* also refuse a launch or restart of the selected
service ([sessions-and-launch.md](./sessions-and-launch.md), Launch preflight).

```rust
pub(crate) enum Violation {
    BlankName { scope: DeclScope, target: PaneTarget },
    DuplicateName { name: String },
    DuplicateTarget { scope: DeclScope, target: PaneTarget, names: Vec<String> },
    NegativeTarget { scope: DeclScope, name: String, axis: Axis, value: i64 },
    HealthTargetEmpty { scope: DeclScope, name: String },
    HealthTimeout { scope: DeclScope, name: String, value: f64 },
    LogProbeInteractive { scope: DeclScope, name: String },
    LogProbeRegex { scope: DeclScope, name: String, cause: String },
    UptimeProbeInteractive { scope: DeclScope, name: String },
    UptimeDuration { scope: DeclScope, name: String, value: String },
    StartupRetries { scope: DeclScope, name: String, value: i64 },
    StartupDelay { scope: DeclScope, name: String, value: f64 },
    StartupInteractive { scope: DeclScope, name: String },
    RotateSize { value: i64 },
    MaxRotations { value: i64 },
    Retention { value: i64 },
    PortLiteral { scope: DeclScope, name: String, value: i64 },
    PortExpression { scope: DeclScope, name: String, value: String },
    CwdAbsolute { scope: DeclScope, name: String, value: String },
    CwdOutside { scope: DeclScope, name: String, value: String },
    EnvKey { scope: DeclScope, name: String, key: String },
    EnvNul { scope: DeclScope, name: String, key: String },
    EnvReference { scope: DeclScope, name: String, key: String, reference: String },
    DependsOnSelf { scope: DeclScope, name: String, dep: String },
    DependsOnUnknown { scope: DeclScope, name: String, dep: String },
    DependsOnInteractive { scope: DeclScope, name: String, dep: String },
    DependsOnCycle { scope: DeclScope, path: Vec<String> },
    HealthVariable { scope: DeclScope, name: String, variable: String },
}
pub(crate) enum Axis { Window, Pane }
```

```text
# reference: service_manifest/modules/manifest/validator.py:56-452
 1  names        both lists as one sequence, project first: name.trim() == "" -> BlankName (and not counted);
                 a name seen before -> DuplicateName, once per repeat
 2  targets      per list: a target used by two or more services -> DuplicateTarget, in first-use order;
                 the same target in the two scopes is no violation (different sessions)
 3  negatives    per list, per service: window < 0, then pane < 0 -> NegativeTarget
 4  health       per list, per service with health:
                   target.trim() == ""                       -> HealthTargetEmpty
                   timeout present and <= 0                  -> HealthTimeout
                   log:    interactive (checks)              -> LogProbeInteractive
                           else target not empty and not a regex (Health probes)  -> LogProbeRegex
                   uptime: interactive (checks)              -> UptimeProbeInteractive
                           else target not empty and not an uptime duration       -> UptimeDuration
 5  startup      per list, per service with startup: retries < 0 -> StartupRetries; retry_delay < 0 ->
                 StartupDelay; retries > 0 on an interactive (checks) service -> StartupInteractive
 6  logs         rotate_size_bytes <= 0 -> RotateSize; max_rotations < 0 -> MaxRotations;
                 retention_seconds < 0 -> Retention
 7  port         per list: Literal(n) with n <= 0 -> PortLiteral; Expression not a port expression -> PortExpression
 8  cwd          per list: starts "/" -> CwdAbsolute; else not inside scope -> CwdOutside            launch
 9  env          per list, per key in order: key not a NAME -> EnvKey; value holds NUL -> EnvNul;
                 each malformed reference -> EnvReference                                         launch
10  depends_on   per list; the project list has no scope name, the workspace list has "workspace":
                   a dep holding "/" is local only when it starts "<scope name>/", which is then removed;
                   any other is cross-scope and skipped here
                   local dep == the service's name -> DependsOnSelf
                   local dep naming no service of the list -> DependsOnUnknown
                   local dep naming an interactive (checks) service with no health -> DependsOnInteractive
                   the local edges -> the first cycle of a depth-first walk in declaration order, as the node path
                   with its first node repeated at the end -> DependsOnCycle, at most one per list
11  health vars  only when env_file is Some: per list, per service whose health is not log:
                   effective = env_file's pairs, then the service's env resolved over it in order (an entry with
                   a missing reference is left out); each reference of target missing from effective, not a key
                   of env, and not starting "WINTER_" -> HealthVariable
```

A cross-scope `depends_on`, a feature service's `<env>/<svc>` spelling, and a cross-scope cycle are not checked here;
they are bounded at launch by the dependency deadline ([sessions-and-launch.md](./sessions-and-launch.md),
Dependencies).

### Env file, static parse

```rust
// Ok(None): no env_file declared, or the file absent. Err: DeclarationError::Read or NotUtf8 naming the file.
pub(crate) fn env_file(files: &dyn ReadFiles, root: &Path, decls: &Declarations)
    -> Result<Option<Vec<(String, String)>>, DeclarationError>;
```

```text
# reference: service_manifest/modules/manifest/env.py:23-53, env_reader.py; used only by validate's health vars
path        <root>/<env_file>, the workspace root for both scopes, as the reference's doctor reads it; read with
            files.read
absent      None: the health-vars check is skipped
not UTF-8   a DeclarationError::NotUtf8 naming the file
read error  a DeclarationError::Read naming the file and the operating system's message
per line    trimmed; empty or starting "#" skipped; a leading "export " and the white space after it removed;
            no "=" skipped; KEY = trimmed text before the first "=", empty skipped; VALUE = the rest, with one pair
            of matching outer quotes (' or ") removed; a later KEY replaces an earlier one; no expansion
```

The launch and health paths never use this parse; they source the file in a shell
([sessions-and-launch.md](./sessions-and-launch.md), Scope and sources).
