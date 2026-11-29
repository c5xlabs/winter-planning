# Provision commands

The `provision` and `clean` commands: their options, refusals, environment selection, and the order in which one
invocation loads, plans, and runs. Their arguments and options are the `provision` and `clean` rows of
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md), Commands, and
their pattern shape that file's env-level shape; shape C and the no-match line are those of
[output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md); endings are the
`Termination`s of
[results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
Handlers are parsed as [provision-declarations.md](./provision-declarations.md) gives; selection and ordering are
[plan.md](./plan.md), the run [execution.md](./execution.md), preview [preview.md](./preview.md), and the events
[events.md](./events.md). Reference locations are paths under `tools/winter-cli/src/winter_cli/` of the
`winter-workspace` repository at `b57b020`. Message wording is the binary's own (`decision:functional-parity`).

## System

```text
commands/provision.rs ─┐
commands/clean.rs     ─┴► provision::run(ports, env, diagnostics, start, request, sink)
                           each command file's one domain call; the files differ only in the Request they build
                           ├─ the load, the [provision] parse, the registry read, select        (Running, below)
                           ├─ plan::build                                                       (plan.md)
                           └─ preview::run under --dry-run, else execute::run            (preview.md, execution.md)
env_destroy::destroy  ───► provision::teardown                                                  (teardown.md)
```

## Domain

```rust
// crates/core/src/provision.rs — product:ordered-preparation, product:targeted-resource-actions
// engineering:provision-plan-authority: one Request type for both commands, so preview and execution share selection
pub enum Stage { Dependency, Resource, Data }              // "dependency" | "resource" | "data"; chain order
pub const CHAIN: [Stage; 3] = [Stage::Dependency, Stage::Resource, Stage::Data];
pub enum HandlerScope { Workspace, Environment, Worktree } // "workspace" | "feature-environment" | "feature-worktree"
pub enum Action { Apply, Destroy, Reset, Clean }           // "apply" | "destroy" | "reset" | "clean"

// One [[provision.<stage>]] entry, as provision-declarations.md parses it; commands are never empty lists
pub struct Handler {
    pub stage: Stage,
    pub index: usize,                     // position within its stage's list, from 0: declaration order
    pub scope: HandlerScope,
    pub name: Option<String>,
    pub apply: Vec<String>,
    pub destroy: Option<Vec<String>>, pub reset: Option<Vec<String>>, pub clean: Option<Vec<String>>,
    pub required_services: Vec<String>,   // as declared; validated by plan.md, Required services
    pub project: Option<String>,
}
impl Handler {
    // "project/<stage>[<scope>]", the reference's label (execution_service.py:387-389); every handler's source is
    // "project", since no extension manifest is read (decision:workspace-provision-handlers). Two unnamed handlers of
    // one stage and scope share a label; events carry `name` beside it (events.md)
    pub fn label(&self) -> String;
}

pub struct Request {
    pub patterns: Vec<String>,   // PATTERNS, as given
    pub stage: Option<Stage>,    // --stage
    pub action: Action,          // provision: Destroy with --destroy, Reset with --reset, else Apply; clean: Clean
    pub seed: bool,              // --seed
    pub name: Option<String>,    // --name, as given; parsed by plan.md, Selector
    pub service_check: CheckMode,
    pub dry_run: bool,           // --dry-run
}
pub enum CheckMode {
    Run,                         // the default
    Bypass,                      // --no-service-check: not run, and named as bypassed in the result
    Off,                         // ws destroy's teardown: no stage requires a service (teardown.md)
}

// The command file's entry. A Termination from the sink is handed back as Ran(RunEnd::Stopped(it))
pub(crate) fn run(ports: &Ports<'_>, host: &dyn ProviderHost, interrupts: &Interrupts, env: &ProcessEnv,
    diagnostics: &mut Diagnostics<'_>, start: &Path, request: &Request, sink: &mut ProvisionSink<'_>)
    -> Result<Provisioned, ProvisionError>;
// host and interrupts: the command file passes cx.host and cx.interrupts; interrupts is what run defers
// (execution.md, Interrupts), and both go into the DispatchPorts of Running, step 8
pub(crate) enum Provisioned {
    NoMatch { line: String },   // Running, step 3; the command file writes line on stdout, also under --json
    Ran(RunEnd),                // Completed { success: every phase ended Ok and Plan.missing is empty }, or
                                // Stopped(the sink's ending)
    Interrupted(RunEnd),        // execution.md, Interrupts: the command file ends as Termination::Aborted
                                // { interrupted: true } once the closing events are written
}
// the failures before any phase starts; the command file maps Config -> Termination::Config, Command ->
// Termination::Command(CommandError::Provision), EnvName -> Termination::Command(CommandError::EnvName), Selection ->
// Termination::Command(CommandError::Selection), Internal -> Termination::Internal, each box as it is
pub(crate) enum ProvisionError {
    Config(Box<ConfigError>), Command(ProvisionCommandError), EnvName(EnvNameError), Selection(SelectionError),
    Internal(Box<InternalError>),
}

// crates/core/src/termination.rs — CommandError::Provision holds it (results-and-exit-codes.md, Domain), exit 1
#[derive(Debug, thiserror::Error)]
pub enum ProvisionCommandError {
    ResetWithDestroy,                                   // "--reset and --destroy are mutually exclusive"
    SeedWithoutResourceStage,                           // "--seed requires --stage resource"
    SeedWithAction { flag: &'static str },              // "--reset" | "--destroy"
    SeedWithName,
    ActionWithoutTarget { flag: &'static str },         // "--reset" | "--destroy" with neither --stage nor --name
    SelectorShape { selector: String },                 // not <scope>.<name> with both parts non-empty
    SelectorScope { selector: String, token: String },  // token not "workspace", "feature", or "worktree"
    SelectorUnmatched { selector: String, scope: HandlerScope, name: String },
    SelectorStage { selector: String, resolved: Stage, given: Stage },
    EnvMissing { env: String, path: PathBuf },          // "environment <env> does not exist (expected <path>); run
                                                        //  `winter ws init <env>`"; Running, step 4, when no
                                                        //  selected env exists
    ServiceToken { label: String, name: Option<String>, token: String, fault: TokenFault },   // plan.md
}
pub enum TokenFault {
    Shape,                                              // not <scope>/<service> with both parts non-empty
    OtherEnv { env: String },                           // a feature scope other than the phase's env
    EnvInWorkspacePhase { env: String },                // a feature scope in a workspace-scope handler's token
}
// No variant holds a rendered message (results-and-exit-codes.md). The reference's ambiguous-selector error
// (provision_service.py:548-553) has no variant: names are unique within a scope (provision-declarations.md,
// NameDuplicate) and there is one source, so a selector matches at most one handler.
```

## Interfaces

### Options

| Option               | `provision` | `clean` | `Request`                                    | Meaning                                             |
| -------------------- | ----------- | ------- | -------------------------------------------- | --------------------------------------------------- |
| `PATTERNS...`        | required    | same    | `patterns`                                   | env-level patterns; Selection below                 |
| `--stage STAGE`      | yes         | yes     | `stage`                                      | one stage in place of the chain (plan.md, Stages)   |
| `--destroy`          | yes         | —       | `action = Destroy`                           | each selected handler's `destroy`                   |
| `--reset`            | yes         | —       | `action = Reset`                             | `reset`, else `destroy` then `apply`, else `apply`  |
| `--seed`             | yes         | —       | `seed`                                       | stages resource then data, both apply               |
| `--name SCOPE.NAME`  | yes         | yes     | `name`                                       | one named handler (plan.md, Selector)               |
| `--no-service-check` | yes         | yes     | `service_check = Bypass`                     | bypass of service-check.md, disclosed in the result |
| `--dry-run`          | yes         | yes     | `dry_run`                                    | preview.md; runs no command and starts no service   |
| `--json`             | yes         | yes     | the command file's choice of the sink's form | NDJSON events (events.md) in place of the text      |

No action prompts, under `--json` or not, interactive or not:
`decision:running-environments/resource-provisioning/shared-cleanup-policy`. An explicit `--name workspace.<name>` is
the one authorization a shared destructive action needs (plan.md, Phases).

### Refusals

```text
# reference: modules/provision/command.py:92-113, clean_command.py:81-82; command-surface.md, Combination rules
the command file, before the domain call, in this order; the first is reported; exit 1; nothing read or written
provision   --reset with --destroy                              -> ResetWithDestroy
            --seed without --stage resource                     -> SeedWithoutResourceStage
            --seed with --reset or --destroy                    -> SeedWithAction
            --seed with --name                                  -> SeedWithName
            --reset or --destroy with neither --stage nor --name -> ActionWithoutTarget
            each PATTERN, the env-level shape                   -> SelectionError (command-surface.md, Pattern shapes)
clean       each PATTERN, the env-level shape                   -> SelectionError
```

### Selection

```text
# product:targeted-resource-actions
# reference: modules/provision/handler.py:74-115, modules/workspace/pattern_match.py:48-68
literal    a PATTERN with none of * ? [; env_name::check(each literal), argument order (env-names.md)
           -> ProvisionError::EnvName, exit 1
           registered deviation, decision:parallel-workspaces/environment-lifecycle/env-name-grammar: the reference
           checks the pattern shape alone
names      the literals, without repeats, sorted by code point, each kept whether or not it names an environment;
           then, when some PATTERN is a glob, the environments present (location-listing.md) whose name fnmatchcase
           matches a glob and is no literal, sorted; a name a glob selects is checked as a literal is
           # the reference's resolve_name_patterns; env_selection::reach is not used, since its UnknownEnv refusal
           # is decision:parallel-workspaces/target-selection's, made for parallel-workspaces' commands
unknown    a literal that names no environment is not refused here; Running, step 4, handles it
no names   only globs were given and none matched -> Provisioned::NoMatch, the line
           "No environments matched: <patterns joined by ' '>", stdout, also under --json; exit 0
```

env-names.md is
[../../../parallel-workspaces/environment-lifecycle/spec/env-names.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/env-names.md)
and location-listing.md
[../../../../delivered/parallel-workspaces/repository-catalog/spec/location-listing.md](../../../../delivered/parallel-workspaces/repository-catalog/spec/location-listing.md).

### Running

```text
# reference: modules/provision/handler.py:74-96, provision_service.py:196-324
steps 1-9 are run's; every refusal before step 8 writes no event and runs no command
  1. root discovery and the load (configuration-model.md); a failure is ProvisionError::Config, exit 1
  2. the registry read (lock-and-state.md); a refusal is ProvisionError::Config, exit 1
  3. Selection above: the names, or NoMatch, which ends the run here, exit 0
  4. missing: the selected envs, in Selection order, whose <root>/<env> is not a directory, checked once here,
     --dry-run included (product:preparation-partial-results)
     every selected env missing -> ProvisionCommandError::EnvMissing naming the first, exit 1, before the [provision]
     parse, any phase, or any event: nothing runs, the Workspace phase included, so `provision typo --name
     workspace.db --destroy` is refused with nothing run, and `provision typo` with a malformed table says the
     environment does not exist, as in the reference, which checks the directory before it parses
     (provision_service.py:232-252)
     otherwise the missing envs go to step 7 apart from the rest, and each is reported after the last phase
     (execution.md, Missing environments); the run then exits 1
     registered deviation, decision:running-environments/resource-provisioning/missing-environment-outcome: the
     reference raises at the first missing env, inside its loop over the envs (handler.py:82-92), so the envs after it
     never run
  5. the [provision] parse; a malformed table is ProvisionError::Config holding ConfigError::ProvisionEntry, exit 1
     (provision-declarations.md, Domain); after Selection and step 4, as the reference parses it only once an
     environment's run starts, after its directory check (handler.py:76-79, provision_service.py:232-252,494-497), so
     a glob matching nothing exits 0 with a malformed table
  6. the selector, when --name was given (plan.md, Selector); a refusal is ProvisionError::Command, exit 1
  7. plan::build(handlers, request, Shared::Run, selector, present, missing) (plan.md), present the selected envs
     that exist; a refusal is ProvisionError::Command, exit 1
     # every selected handler's service tokens are checked here, before any phase (plan.md, Required services)
     the Env phases of the missing envs go to Plan.missing, and the Workspace phase serves only the present envs
  8. --dry-run -> preview::run(plan) (preview.md); else execute::run(plan) (execution.md); either is handed the
     invocation's DispatchPorts, built here from ports, host, interrupts, and env, the loaded Workspace, and the
     list one services::builtin() call answered (execution.md, Domain); under --dry-run with text output, once preview::run
     answers Completed, the command file writes the disclaimer line of preview.md, Flows, text, on stdout
  9. the exit: 0 when every phase ended Ok and Plan.missing is empty; 1 (Termination::Reported) otherwise; a Stopped run
     ends with the sink's ending; an Interrupted run ends as Termination::Aborted { interrupted: true }, exit 1
lock-and-state.md = ../../../../delivered/parallel-workspaces/workspace-configuration/spec/lock-and-state.md
configuration-model.md = ../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md
```
