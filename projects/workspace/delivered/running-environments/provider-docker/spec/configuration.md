# Docker configuration

The docker provider's configuration file, how it loads, and the services it declares. The provider implements
`ServiceProvider` of [provider-contract.md](../../service-orchestration/spec/provider-contract.md), which owns
activation, ownership, selection, and fan-out. Reference locations are paths under `src/` of the `winter-service-docker`
repository at `3d3f692`; `hooks/` and `workflow/` paths are from that repository's root.

## System

```text
module      crates/core/src/services/docker.rs; Backend::Docker; first in provider order: Box::new(Docker::default())
            is the first entry of builtin() (provider-contract.md, Provider set)
directory   <root>/.winter/config/service-docker/          # its config.toml activates the provider
reads       <root>/.winter/config/service-docker/config.toml, nothing else
            config.local.toml in that directory is not read: the reference has no overlay (docker_orchestrator/
            manifest.py:144-225)
            the compose files it names are read by docker compose, never by the binary
writes      nothing; env_state(root, env) answers vec![]: nothing under <root>/<env> is the provider's, so ws
            destroy removes nothing for it (provider-contract.md, Domain)
```

The reference's Python pieces that the binary does not reproduce, each replaced in-process
(`product:docker-compose-scopes`, `engineering:docker-native-control`):

| Reference                                                                                  | Replaced by                                                                                        |
| ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| `workflow/service`, `docker_orchestrator/cli.py:196-241`: exits `2` and `3`, argv echo     | `ServiceProvider` calls; no action is unknown (provider-contract.md, Invocation)                   |
| `describe` and `catalog` actions, `cli.py:33-85`                                           | `declared`, below                                                                                  |
| `WINTER_EXT_CONFIG_DIR` and `.winter/config/winter-service-docker/`, `manifest.py:111-128` | the fixed directory above; the old directory is refused by provider-contract.md, Activation        |
| `ComposeClient`, `compose_client.py:93-190`                                                | the program port, [compose-calls.md](./compose-calls.md)                                           |
| `workflow/doctor.sh`                                                                       | `doctor`, [capability-limits.md](./capability-limits.md), Doctor                                   |
| `hooks/destroy-worktree.sh`                                                                | `ws destroy`'s service stop through `service down <env>` ([lifecycle.md](./lifecycle.md), Destroy) |
| `hooks/init-worktree.sh`                                                                   | nothing: it only prints a note on stderr                                                           |
| `scaffold.py`                                                                              | nothing: it belonged to the removed `ext new` surface (provider-contract.md, System)               |

## Domain

```rust
// crates/core/src/services/docker.rs — engineering:docker-native-control, engineering:docker-declaration-conformance
// One per builtin() call, so one per command and never shared between commands (provider-contract.md, Provider set).
// OnceLock, since the dispatch calls `status` for several cells at once through one &Docker. `pub` and re-exported by
// name from lib.rs, permanently, as provider-contract.md, Visibility, gives the interface, so a test reaches it before
// builtin() does. Its one field is private and its signature names only the contract's types, so no other item of
// docker.rs is exposed with it.
#[derive(Default)]
pub struct Docker { config: OnceLock<Result<DockerConfig, ConfigFault>> }

// The loaded config.toml. Paths are absolute: a relative one is joined to the configuration directory, never to the
// binary's working directory (product:docker-compose-scopes), and every path is then cleaned lexically as Go's
// filepath.Clean does: `.` parts dropped, `x/..` collapsed, repeated and trailing `/` removed, no link resolved. The
// cleaned path is the one passed to `-f` and the one the ownership check compares (compose-calls.md, Ownership).
pub(crate) struct DockerConfig {
    pub project_prefix: Option<String>,             // None when absent or falsy; see load
    pub environment_compose_file: Option<PathBuf>,  // None when absent or ""
    pub workspace_compose_file: Option<PathBuf>,    // None when absent or ""
    pub env_services: Vec<String>,                  // scope = "project", in declaration order
    pub workspace_services: Vec<String>,            // scope = "workspace", in declaration order
}

pub(crate) enum ScopeKind { Env, Workspace }        // Workspace exactly when Target.scope == "workspace"

impl DockerConfig {
    pub fn services(&self, kind: ScopeKind) -> &[String];         // env_services or workspace_services
    pub fn compose_file(&self, kind: ScopeKind) -> Option<&Path>; // environment_ or workspace_compose_file
}

pub(crate) enum ConfigFault {
    Read { cause: String },                         // the file exists but cannot be read
    Toml { cause: String },                         // the TOML library's message (decision:toml-parity)
    LegacyComposeFile,                              // a top-level `compose_file` key
    NotString { key: &'static str },                // environment_compose_file, workspace_compose_file
    SameComposeFile { path: PathBuf },              // both compose files resolve to one path
    ServiceNotTableList,                            // `service` is not an array of tables
    MissingName { index: usize },                   // 0-based; absent, not a string, or ""
    InvalidScope { name: String },                  // not "project" or "workspace"
    DuplicateName { name: String },                 // across both scopes
    PortName { name: String },                      // a feature service whose uppercase name is not [A-Z0-9_]+
    PortNameCollision { first: String, second: String },  // two feature services with one uppercase name
    BandCapacity { name: String, position: usize, ports_per_env: i64 },   // position >= ports_per_env
}
```

`load` reads through `call.files` ([provider-contract.md](../../service-orchestration/spec/provider-contract.md),
Domain). `ports_per_env` is `call.ports_per_env`.

## Data

### config.toml

| Key                        | Type                     | Rule                                                                               |
| -------------------------- | ------------------------ | ---------------------------------------------------------------------------------- |
| `project_prefix`           | any                      | Optional. Not falsy: the project-name prefix in place of `service_prefix`.         |
| `environment_compose_file` | string, a path           | Optional. The compose file of every feature scope.                                 |
| `workspace_compose_file`   | string, a path           | Optional. The compose file of the `workspace` scope.                               |
| `service`                  | array of tables          | Optional. Each `[[service]]` declares one service.                                 |
| `service[].name`           | non-empty string         | Required. Unique across both scopes.                                               |
| `service[].scope`          | `project` \| `workspace` | Optional, `project` when absent.                                                   |
| `compose_file`             | —                        | Refused: `ConfigFault::LegacyComposeFile`, whose message names the two keys above. |

```text
# reference: docker_orchestrator/manifest.py:144-225
load(root)                               once per command; every later call reuses the result, Ok or Err
  read <root>/.winter/config/service-docker/config.toml           -> Read
  parse TOML                                                       -> Toml
  `compose_file` present                                           -> LegacyComposeFile
  environment_compose_file, workspace_compose_file false, 0, 0.0, [], or {} -> None, as Python's `or None`
  environment_compose_file, workspace_compose_file any other non-string        -> NotString
  both present and equal once resolved                             -> SameComposeFile
  project_prefix false, 0, 0.0, "", [], or {}                      -> None, as Python's `or None`; a string as written;
                                                                      any other value as the TOML library displays
                                                                      it (decision:functional-parity)
  `service` present and not an array of tables                     -> ServiceNotTableList
  per [[service]], in order: name -> MissingName; scope -> InvalidScope; name seen before -> DuplicateName
  per feature service (scope = "project"), in order, at its 0-based position i among them
      decision:running-environments/provider-docker/port-assignment; the substitution it guards is
      compose-calls.md, Compose environment
      its Unicode uppercase form not matching ^[A-Z0-9_]+$      -> PortName
      that form equal to an earlier feature service's           -> PortNameCollision
      i >= call.ports_per_env                                   -> BandCapacity
      workspace services get no substitution and are not checked
# registered deviation, decision:running-environments/provider-docker/port-assignment: the reference accepts every
# name, lets a later uppercase duplicate replace an earlier one's port, and computes ports past the band
  any other key, top-level or in a [[service]] table
      -> one warning on stderr per key naming it and the file; the key is otherwise ignored
         (engineering:docker-declaration-conformance: an unsupported field is named before launch)
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (engineering:docker-declaration-conformance): the reference ignores an unknown key silently (manifest.py, load)
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (product:docker-compose-scopes): the reference accepts one file for both scopes, so a Whole `up` of a feature scope
# started the workspace's services in <prefix>-<env>; SameComposeFile keeps each scope's compose selection pure
```

## Interfaces

### Load failure

```text
# product:docker-compose-scopes: missing or obsolete configuration is diagnosed the same way by every action
any ConfigFault
  declared                        -> Err(ProviderFailure { exit: 1, message: <path>: <fault> })
                                     provider-contract.md, Ownership and `service catalog`, report it
  up, down, status, restart, logs -> Err(ProviderFailure { exit: 1, same message }); no docker call is made
# reference: catalog answers {"services": []} (cli.py:60-85); every other action ends with a traceback, exit 1
```

### Declared services

```text
# product:docker-capability-limits: catalog and ownership come from configuration, never from containers, so a
# service whose containers are stopped or absent is still declared
declared(call) -> Ok(workspace_services as Declared { scope: Workspace }, then env_services as
                     Declared { scope: Env }), each in declaration order
               no process is started
```

The configuration-level checks of a scope, the same for every action, are [compose-calls.md](./compose-calls.md), Scope
preconditions.
