# Provision preview

`provision --dry-run` and `clean --dry-run`: the [plan](./plan.md) rendered as events, with every check that needs no
command, no lookup, and no service call. Preview starts no handler command, no lookup, and no provider action but
`declared`, and writes no file. Its events are those of [events.md](./events.md); its refusals before any phase are
[commands.md](./commands.md), Running, as for a real run. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`.

## Domain

```rust
// crates/core/src/provision/preview.rs — product:declared-cleanup-scope, engineering:provision-plan-authority
pub fn run(ports: &Ports<'_>, diagnostics: &mut Diagnostics<'_>, workspace: &Workspace,
    registry: &BTreeMap<String, i64>, plan: &Plan, dispatch: &DispatchPorts<'_>, sink: &mut ProvisionSink<'_>)
    -> Executed;
    // dispatch: the invocation's, as execute::run receives it (execution.md, Domain); read only for services::active
    // and `declared`, and not at all when every stage's `required` is empty
    // Completed or Stopped; never Interrupted: preview does not defer the interrupt

pub enum Unverified {        // what a preview cannot establish without running something
    ScopeEnvironment,        // "scope_environment": bands and lookups are not resolved; identity() alone is checked
    ServiceState,            // "service_state": required services are not observed, started, or waited for
}
```

## Flows

```text
# product:declared-cleanup-scope; reference: modules/provision/provision_service.py:257-265,326-458
preview::run(plan)
  per phase, in order, with the run's boundaries of execution.md, Failure boundaries:
    Started
    Env phase      <root>/<env> not a directory -> Precondition EnvMissing, as the run
    per stage:     SubtargetStarted; no step -> NoHandlers
      required     not empty and service_check Run: services::active, then declared_index with ReadDeclared::Always and its collision(), as
                   service-check.md, Check, steps 1-2; NoProvider, a collision, or Unknown -> a failed stage, as
                   the run, with a ServiceCheck event whose status is "failed"; no `status`, `up`, or poll
      per step:    notice -> HandlerWarn, wherever the run writes it
                   per leg -> identity(<the phase's scope>) (scope-identity.md), pure, at the first acting leg
                   of the phase only, where the run would call scopes.launch (execution.md, Scope environments);
                   UnknownScope or an index fault -> Precondition Scope, as compute(Launch) would refuse it; a phase
                   with no acting leg checks none, and ends as the run would
                   then PlanHandler: the leg's action and commands, label, name, scope, required services and
                   what the check would do, every working directory, shared, project, unverified
                   `project` set and <root>/<env>/<project> not a directory -> HandlerWarn ProjectMissing; under
                   apply, destroy, reset also Precondition ProjectWorktreeMissing, as the run
    Finished       Ok unless a precondition or a failed stage above; not_attempted as the run would leave it
  then, for each Env phase of Plan.missing, its Started and Finished, as execution.md, Missing environments
  the exit is the run's rule (commands.md, Running, step 9): a preview that finds what the run would refuse exits 1
text   preview::run writes no disclaimer and no event for one; the provision and clean command files write it
       (commands.md, Running, step 8): after a preview::run that answered Completed, under text output alone, one
       line on stdout: commands run through `sh -c` with the caller's permissions; a working directory is where a
       command starts, not a limit on what it can reach (product:declared-cleanup-scope); --json carries no such
       line; ws destroy --dry-run, whose preview::run teardown.md calls, writes none, as the reference writes none
       there; the reference's provision --dry-run writes none either, and the line is
       product:declared-cleanup-scope's addition
```

What one `plan_handler` shows, against the reference's `plan_handler` (`provision_reporter.py:331-357`):

| Shown                    | Value                                                                                     |
| ------------------------ | ----------------------------------------------------------------------------------------- |
| action, commands         | the leg's action and command list; a reset's `[destroy, apply]` is two events, as the run |
| target                   | the phase's `started` event; `shared` true for a workspace-scope handler                  |
| source, label, name      | `"project"`, the handler's label, its `name` or null                                      |
| working directory        | `cwd` the reference's string; `cwds` every directory the leg would run in, resolved       |
| required-service effects | `required_services`; `service_check_preview`, below                                       |
| what was not verified    | `unverified`: `scope_environment` always; `service_state` when `required_services` is set |

`service_check_preview` is the tokens the check would observe, start when not running, and wait for, joined `","`;
`"skipped"` under `--no-service-check` (Bypass); null when the handler requires none. `cwd` of a workspace-scope handler
is `<root> (workspace root, shared by: <envs joined ", ">)`, of a feature-worktree handler
`<root>/<env>/<project-repo> (once per project repo)`, else the directory itself.

Registered deviations:

- `decision:running-environments/resource-provisioning/preview-disclosure`: preview writes the `NoDestroy` and
  `ResetDegraded` warnings the run writes, lists every resolved working directory, marks shared and unverified effects,
  and fails on a missing env, scope identity, project worktree, provider, or declared service, where the reference plans
  silently and finishes `ok` (`provision_service.py:407-458`, whose docstring names the warning gap).
- `decision:running-environments/resource-provisioning/service-precondition-policy`: `service_check_preview` names the
  services the check would start, not their scopes (`provision_service.py:96-113`).

scope-identity.md is
[../../../../delivered/running-environments/scope-environment/spec/scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md).
