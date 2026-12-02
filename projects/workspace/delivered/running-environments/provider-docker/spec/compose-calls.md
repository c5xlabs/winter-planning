# Compose projects and docker calls

How the docker provider names a scope's compose project, the environment and argv of every `docker` call it makes, and
how a call's result becomes a `ProviderFailure`. Every call goes through the program port of
[child-processes.md](../../../../delivered/parallel-workspaces/repository-catalog/spec/child-processes.md), never
through a Docker API library. Reference locations are paths under `src/` of the `winter-service-docker` repository at
`3d3f692`.

## Domain

```rust
// crates/core/src/services/docker.rs — engineering:docker-native-control, engineering:docker-resource-ownership
// The one derivation of a scope's compose identity. up, down, status, restart, logs (per target), and ws destroy
// (through down) all call it, so a project_prefix override never differs between them (product:docker-compose-scopes).
pub(crate) struct ComposeScope {
    pub scope: String,          // Target.scope, or a pattern's scope segment
    pub kind: ScopeKind,
    pub project: String,        // <prefix>-<scope>
    pub file: PathBuf,          // DockerConfig::compose_file(kind)
}
fn compose_scope(config: &DockerConfig, service_prefix: &str, scope: &str, host: &dyn ProviderHost)
    -> Result<ComposeScope, Precondition>;

pub(crate) enum Precondition {
    Empty,                      // the scope declares no service and has no compose file
    NoPrefix,                   // project_prefix unset and service_prefix ""
    NoComposeFile,              // the scope declares services and has no compose file
    ComposeFileMissing,         // the scope's compose file is configured and is not a regular file
}

// The answer of the ownership check (Ownership, below).
pub(crate) enum Ownership { Owned, Foreign { project: String, config_files: String } }
```

## Interfaces

### Project names

```text
# reference: docker_orchestrator/env_context.py:61-100
prefix      config.project_prefix when Some, else call.service_prefix
project     <prefix>-<scope>              e.g. myapp-alpha, myapp-workspace
            the name is passed as written; docker compose refuses one that is not a valid project name, and that
            refusal is the call's failure
project label
            a container is in the project exactly when its com.docker.compose.project label equals project; the
            label is matched exactly, never as a prefix (engineering:docker-resource-ownership)
```

### Ownership

```text
# product:precise-service-selection, product:docker-compose-scopes, engineering:docker-resource-ownership
# registered deviation, decision:running-environments/provider-docker/project-ownership: the reference trusts the
# project name alone, so two workspaces with one service_prefix, "winter" by default, and one
# env name shared <prefix>-<env>, and a stop or destroy in one removed the other's containers
owned       a container is this workspace's exactly when its com.docker.compose.project.config_files label, split at
            ",", holds F, the cleaned absolute compose file of compose_scope (configuration.md, Domain), as an
            identical string; compose writes the cleaned absolute form of each -f path into that label, and F is
            already in that form; so a container created under the old .winter/config/winter-service-docker/
            directory is foreign, and is removed by hand (answer, below)
foreign     a container of the project whose label does not hold F, an absent label included
when        before the first effect and before any container is reported:
              up, down, status     the project check call, once per call, after the scope preconditions
              restart, logs        the label of every container the containers calls returned, all targets first
            the readiness gate polls the project up just started, after the check, and checks nothing again
answer      every container owned, or no container    -> Owned; the action goes on
            any container foreign                     -> Foreign: Err exit 1 naming the project, the foreign
                                                         container's config_files, and F; no docker call with an
                                                         effect is made, no record is written, and status reports
                                                         nothing. The message says how to remove the containers by
                                                         hand when they are this workspace's after all, as those
                                                         created before a compose file moved are:
                                                         `docker compose -p <project> down`, or `docker rm -f <id>…`;
                                                         Winter runs neither
            the check call fails                      -> its failure, Call results
a project's networks carry no such label; down removes them only after the check passed for its containers
```

### Scope preconditions

```text
# product:docker-compose-scopes: an intentionally empty scope is not a missing prerequisite or a failed load
compose_scope(config, service_prefix, scope, host) answers the first that holds, in this order
  services(kind) empty and compose_file(kind) None    -> Empty: the scope is intentionally empty
  prefix ""                                            -> NoPrefix
  compose_file(kind) None                              -> NoComposeFile
  !call.host.is_file(F)                                -> ComposeFileMissing, naming F
which checks an action makes before compose_scope, and its answer to each, are the action's own: lifecycle.md and
observation-and-logs.md
ComposeFileMissing is answered as NoComposeFile by every action, restart and logs included, which name containers and
never pass F to docker; the reference's compose calls failed on a missing file in every action, exit 1
```

### Compose environment

```text
# product:docker-port-values; reference: lifecycle.py:106-136, status.py:88-115
for up, down, and status calls, built from the LaunchEnvironment `env` the call was given (consumers.md):
  Call.remove   env.remove
  Call.env      env.env, then COMPOSE_PROJECT_NAME=<project>, then the substitutions below; a later entry replaces
                an earlier one of the same name
substitutions, when the base below is a decimal integer:
  WSD_PORT_<NAME> = base + i, decimal
    i       0-based position of the service in services(kind), declaration order
    NAME    the service name in Unicode uppercase, no other transformation; for a feature service it is
            [A-Z0-9_]+ and unique, and i < call.ports_per_env, or the load failed (configuration.md, load), so every
            feature substitution is a valid variable name inside the scope's band
  base, up and down          WINTER_PORT_BASE of env.env; a workspace scope has none (scope-identity.md), so it gets no
                             substitution and its compose file names WINTER_WORKSPACE_PORT_BASE itself
  base, status               WINTER_PORT_BASE of env.env, or WINTER_WORKSPACE_PORT_BASE for the workspace scope
                             (status.py:195-200); a status `ps` interpolates the file and reports containers, so the
                             values never reach its result
# decision:running-environments/provider-docker/port-assignment: offsets follow declaration order, so reordering
# feature services moves their ports; a band that itself ends above 65535 is the workspace configuration's, and
# compose refuses such a port
no WINTER_PORT_BASE    a down whose env lacks WINTER_PORT_BASE, as destroy.md, Service stop, gives an env with a
                       directory and no registry record (WINTER_ENV, WINTER_WORKSPACE_PORT_BASE, and
                       WINTER_SERVICE_PREFIX alone), sets no WSD_PORT_* and sets nothing in its place; compose
                       interpolates each unset ${WSD_PORT_X} as a blank string with a warning on stderr, which the
                       provider streams there, and a ${WSD_PORT_X:?…} form fails compose, so that down fails with
                       compose's code (Call results) and nothing is stopped; the provider does not retry it
restart and logs calls get no scope environment and no substitution: they name containers, so no compose file is
interpolated and no launch-time value is demanded (lifecycle.md, Restart; observation-and-logs.md, Logs)
```

scope-identity.md is
[../../../../delivered/running-environments/scope-environment/spec/scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md);
consumers.md is
[../../../../delivered/running-environments/scope-environment/spec/consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md).

### Calls

Every call is `Program::Argv` with `args[0]` `docker`, looked up on the child's `PATH` as `find_program` does
([value-lookups.md](../../../../delivered/running-environments/scope-environment/spec/value-lookups.md), The command
line). `cwd` is the workspace root. `P` is the project, `F` the compose file, `S…` service names, `ID…` container ids.

| Use            | argv after `docker`                                                                                                                                                                                                                                                                        | Env     | Stdin   | Output                   | Reference              |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------- | ------- | ------------------------ | ---------------------- |
| start          | `compose -p P -f F up -d [S…]`                                                                                                                                                                                                                                                             | compose | inherit | `stream` → stderr        | `lifecycle.py:438-444` |
| readiness poll | `compose -p P -f F ps --all --format json`                                                                                                                                                                                                                                                 | compose | inherit | `run`, stdout parsed     | `lifecycle.py:185-194` |
| whole stop     | `compose -p P -f F down`                                                                                                                                                                                                                                                                   | compose | inherit | `stream` → stderr        | `lifecycle.py:280-286` |
| partial stop   | `compose -p P -f F stop S…`, then `compose -p P -f F rm -f S…`                                                                                                                                                                                                                             | compose | inherit | `stream` → stderr        | `lifecycle.py:309-324` |
| status         | `compose -p P -f F ps --all --format json`                                                                                                                                                                                                                                                 | compose | inherit | `run`, stdout parsed     | `status.py:206-212`    |
| project check  | `ps --all --no-trunc --filter label=com.docker.compose.project=P --format {{json (.Label "com.docker.compose.project.config_files")}}`                                                                                                                                                     | compose | null    | `run`, stdout parsed     | —                      |
| containers     | `ps --all --no-trunc --filter label=com.docker.compose.project=P --filter label=com.docker.compose.service=S --filter label=com.docker.compose.oneoff=False --format {{.ID}} {{.Label "com.docker.compose.container-number"}} {{json (.Label "com.docker.compose.project.config_files")}}` | none    | null    | `run`, stdout parsed     | —                      |
| restart        | `restart ID…`                                                                                                                                                                                                                                                                              | none    | inherit | `stream` → stderr        | `restart.py:143-147`   |
| logs           | `logs --timestamps --tail <N\|all> [--since T] [--until T] [--follow] ID`                                                                                                                                                                                                                  | none    | null    | `stream_until` → records | `logs.py:95-123`       |
| daemon check   | `info`                                                                                                                                                                                                                                                                                     | none    | null    | `run`                    | `workflow/doctor.sh`   |
| compose check  | `compose version`                                                                                                                                                                                                                                                                          | none    | null    | `run`                    | `workflow/doctor.sh`   |

```text
Env compose    Compose environment, above: the project check of an up, down, or status call runs on the daemon its
               compose calls reach, whatever DOCKER_HOST or DOCKER_CONTEXT the scope sets
Env none       Call.remove MANAGED_NAMES of scope-identity.md and Call.env empty: the environment OsPrograms gives
               every child without a caller's scope identity (provider-contract.md, Invocation); the containers call and
               the restart and logs calls it guards all run with it, so they reach one daemon
--format       each one argv word, its parts joined by one space
project check  each non-empty stdout line is one JSON string, the container's config_files label ("" when absent)
containers     each non-empty stdout line is <id>, one space, <number>, one space, a JSON string: the config_files
               label; ids are ordered by number ascending, a line whose number is empty or not an integer sorted
               last in output order
               a line of either call that does not read so -> the call is an observation failure, never an empty
               list (engineering:docker-observation-coverage)
T              an OffsetDateTime of LogOptions, as RFC 3339 in UTC: %Y-%m-%dT%H:%M:%S.<nanoseconds>Z
stream → stderr each line of the joined output is written to call.diagnostics.err as it arrives; nothing reaches
               stdout, which carries only the binary's own results
group          up, down, restart, status, and readiness calls: Group::Shared with interrupts Some(call.interrupts),
               so a terminal's SIGINT reaches compose as in the reference, and once an interrupt is pending the
               adapter kills the direct child, reaps it, and the call returns
               logs calls: Group::Own and no interrupts; stream_until's stop answers the interrupt
               project check, containers, daemon check, and compose check calls: Group::Inherit
timeout        none on any call, as in the reference
```

The containers call and the restart and logs rows replace the reference's `docker compose -p P -f F restart S` and
`docker compose -p P -f F logs --no-log-prefix --timestamps … S` (`restart.py:143-147`, `logs.py:113-122`): registered
deviation, decision:running-environments/provider-docker/reference-corrections, under `product:docker-port-values`. A
`com.docker.compose.oneoff=True` container, from `docker compose run`, is excluded, as `compose logs` and
`compose restart` exclude it.

### Program port

`stream`, `stream_until`, and `Group` are [provider-contract.md](../../service-orchestration/spec/provider-contract.md),
Program port, and the threads rule its Threads. A logs reader's child is a docker CLI client, so killing it signals no
container (engineering:docker-observation-coverage).

### Call results

```text
# product:docker-compose-scopes: a backend failure is never a known-stopped or empty result
a call that cannot be started, docker not on PATH included
    -> ProviderFailure { exit: 1, message: "docker cannot be started: <cause>" }
       reference: OSError caught, exit 1 (lifecycle.py:287-289); status let it raise, exit 1
Exit::Code(c), c != 0                -> code c
Exit::Signal(n)                      -> code 256 - n, the code the reference's negative return reached the shell with
an interrupt pending when a call returns
    -> the action stops making calls and returns ProviderFailure { exit: 1, message: "interrupted" }; the dispatch reads
       pending() and ends as provider-contract.md, Fan-out, gives
captured stdout that does not parse as its call requires (ps output, project check, containers)
    -> ProviderFailure { exit: 1, message naming the call and the project }
a captured call's failure message carries its stderr, trimmed
```
