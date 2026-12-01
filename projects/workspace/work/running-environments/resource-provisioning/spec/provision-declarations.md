# Provision declarations

The `[provision]` table of workspace configuration, which declares every provision handler, and how the binary starts
one. Handlers come from workspace configuration alone (`decision:workspace-provision-handlers`), so provisioning reads
no extension manifest. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of the `winter-workspace`
repository at `b57b020`. Selection and ordering are [plan.md](./plan.md)'s, the run [execution.md](./execution.md)'s,
and its events [events.md](./events.md)'s.

Registered deviation, under `decision:workspace-provision-handlers` and `decision:rough-parity`: the reference tool also
collects the `[provision]` table of every adopted extension's `winter-ext.toml`, after the workspace's own
(`modules/provision/provision_service.py:495-517`); the binary collects only the workspace's.

## Domain

```rust
// engineering:provision-plan-authority
// Every way the workspace configuration's [provision] table is malformed; `index` counts from 0. The variants of
// ConfigError::ProvisionEntry in configuration-model.md are these; its pointer to extension-manifest.md is overtaken.
pub enum ProvisionEntryError {
    UnknownSubtarget { key: String },
    NotTableList { key: String, found: ValueType },
    NotTable { key: String, index: usize, found: ValueType },
    UnknownKeys { key: String, index: usize, keys: Vec<String> },
    MissingScope { key: String, index: usize },
    InvalidScope { key: String, index: usize, value: ConfigValue },
    Command { key: String, index: usize, field: CommandField, fault: CommandFault },
    RequiredServicesNotAllowed { key: String, index: usize },
    RequiredServicesType { key: String, index: usize },
    ProjectNotAllowed { key: String, index: usize, scope: String },
    ProjectType { key: String, index: usize },
    ProjectUnknown { key: String, index: usize, project: String, declared: Vec<String> },
    NameType { key: String, index: usize },
    NameDuplicate { key: String, index: usize, name: String, scope: String },
}
pub enum CommandField { Apply, Destroy, Reset, Clean }
pub enum CommandFault {
    Missing, EmptyString, EmptyList,
    ItemNotString { item: usize, found: ValueType },
    EmptyItem { item: usize },
    WrongType { found: ValueType },
}
```

`ConfigValue` and `ValueType` are defined in
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md).
Under `provision` and `clean`, a malformed `[provision]` is a command error, exit 1, as that spec's Unknown keys gives;
under `ws destroy` it is the stage's `ProvisionTeardown` `Config` failure
([destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md), Provision teardown).

## Data

### Provision entry

`[[provision.dependency]]`, `[[provision.resource]]`, and `[[provision.data]]` each hold a list of entries. Closed key
set; an unknown key is an error (`modules/provision/manifest.py:8-253`).

| Key                         | Type                                                       | Rule                                                                                    |
| --------------------------- | ---------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| `name`                      | non-empty string                                           | Optional. Unique within its scope across all sub-targets.                               |
| `scope`                     | `workspace` \| `feature-environment` \| `feature-worktree` | Required.                                                                               |
| `apply`                     | non-empty string, or non-empty array of non-empty strings  | Required.                                                                               |
| `destroy`, `reset`, `clean` | same                                                       | Optional.                                                                               |
| `required_services`         | array of string                                            | Only under `resource` and `data`.                                                       |
| `project`                   | non-empty string                                           | Only with `scope = "feature-environment"`; the `name` of a declared project repository. |

```text
# check order; the first fault found is the one reported           reference: modules/provision/manifest.py
per sub-target key:   unknown sub-target (known: dependency, resource, data)  ->  value is not an array
per entry:            not a table  ->  unknown keys  ->  scope missing  ->  scope invalid
                      ->  apply (missing, empty string, empty array, non-string or empty item, wrong type)
                      ->  destroy, reset, clean, each when present, same faults
                      ->  required_services outside resource/data  ->  required_services not an array of strings
                      ->  project with another scope  ->  project not a non-empty string  ->  project not the
                          explicit `name` of a declared project repository; one declared by `url` alone is not
                          one, and `ProjectUnknown.declared` lists only explicit names (config/workspace.py:91)
                      ->  name not a non-empty string  ->  name duplicated within its scope
```

## Interfaces

### Launch

```text
# product:ordered-preparation, product:preparation-partial-results
# reference: modules/provision/execution_service.py:100-240,340-384; core/extension_invocation.py:16-50
argv          sh -c <command>, one process per command of the action, in order; the first non-zero exit ends
              that working directory's run; each command is a fresh shell, so no variable, directory change, or
              shell option carries from one command to the next
cwd           workspace             <root>
              feature-environment   <root>/<env>, or <root>/<env>/<project> when `project` is set
              feature-worktree      <root>/<env>/<repo>, for every declared project repository, in declaration order
environment   decision:running-environments/resource-provisioning/handler-environment: the Launch environment of
              consumers.md, Launch environment, for the handler's scope, then the names below laid over it, so they
              win over a band key of the same name
                  base     the environment OsPrograms gives every child (child-processes.md): built from the snapshot,
                           never the live process, and without WINTER_LAUNCH_TIME
                  remove   MANAGED_NAMES (scope-identity.md): a caller's stale WINTER_ENV, WINTER_ENV_INDEX,
                           WINTER_PORT_BASE, WINTER_WORKSPACE_PORT_BASE, and WINTER_SERVICE_PREFIX never reach it
                  env      the variables of compute(Launch) for the scope, laid over: the managed variables and every
                           band resolved, command entries run (consumers.md, resolution.md)
                             workspace             scope "workspace": WINTER_ENV=workspace, WINTER_ENV_INDEX=0,
                                                   WINTER_WORKSPACE_PORT_BASE, WINTER_SERVICE_PREFIX, the workspace band
                             feature-environment,  scope <env>: the managed variables of identity(<env>),
                             feature-worktree      WINTER_PORT_BASE included, and the workspace, feature, and
                                                   <env> bands
                  then     WINTER_WORKSPACE_DIR=<root>, WINTER_EXT_DIR=<root>, WINTER_EXT_PREFIX=project,
                           WINTER_EXT_CONFIG_DIR=<root>/.winter/config; kept because existing handler scripts read
                           them, though no extension is involved
                           TRACEPARENT and TRACESTATE of the working directory's span, below
              compute(Launch) runs at most once per scope per invocation, before the first command of that scope's
              first acting handler, and every handler and working directory of the scope gets the same result
              (execution.md, Scope environments); a scope with no acting handler runs no lookup
              registered deviation, decision:running-environments/resource-provisioning/handler-environment: the
              reference lays WINTER_ENV, WINTER_ENV_INDEX, and WINTER_PORT_BASE alone over the caller's whole
              environment (modules/provision/execution_service.py:200-205), gives a workspace-scope handler none,
              and reads no band
identity      compute(Launch) is Err for the scope -> no handler of that scope starts; the phase ends with the error
              as a precondition failure (execution.md, Failure boundaries)
                  UnknownScope   the env is not recorded
                  RecordedIndex  an index fault; registered deviation,
                                 decision:running-environments/scope-environment/incomplete-launch-refusal: the
                                 reference uses the recorded index silently (modules/workspace/env_index.py:129-152)
                  Resolution     a band or lookup failure; registered deviation, handler-environment: the reference
                                 reads no band
                  Interrupted    no failure of the scope: execution.md, Interrupts
              registered deviation, decision:running-environments/scope-environment/incomplete-launch-refusal: the
              reference's build_env_trio derives an index for an unrecorded name
              (modules/workspace/env_index.py:141-147)
span          one operation span per working directory, "provision handler <action>", opened before its first
              command: winter.handler = the handler's label; winter.env on the two feature scopes; winter.repo when
              the directory is a project's; winter.exit_code; failed when the exit is not 0 or a command cannot start
              (child-processes.md, the tracer port)
stdin         inherited from the binary; GIT_TERMINAL_PROMPT is not set by the binary
signals       the child runs in the binary's process group, so a terminal's SIGINT reaches it as well; under
              `provision` and `clean` the call defers the interrupt (execution.md, Interrupts)
limits        no timeout and no output limit
read back     the child's stderr merged into its stdout, read line by line as written, the terminator stripped;
              per working directory CmdStarted, one CmdOutputLine per line, and CmdCompleted with the exit code
              (reconciliation.md, Events and text), as destroy.md, Provision teardown, maps them
failure       a command that cannot be started, a missing working directory included
                  -> one RepoError "provision command — <cause>" with the handler's label; the handler ends, and
                     its later working directories are not attempted
              `project` set and <root>/<env>/<project> not a directory
                  -> apply, destroy, reset: the run ends with that error before the handler starts a command
                     clean: that handler fails with it, and the run goes on
```

child-processes.md is
[../../../../delivered/parallel-workspaces/repository-catalog/spec/child-processes.md](../../../../delivered/parallel-workspaces/repository-catalog/spec/child-processes.md),
reconciliation.md
[../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md),
scope-identity.md
[../../../../delivered/running-environments/scope-environment/spec/scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md),
consumers.md
[../../../../delivered/running-environments/scope-environment/spec/consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md),
and resolution.md
[../../../../delivered/running-environments/scope-environment/spec/resolution.md](../../../../delivered/running-environments/scope-environment/spec/resolution.md).
