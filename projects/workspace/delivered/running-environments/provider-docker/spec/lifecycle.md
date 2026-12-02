# Docker lifecycle

What the docker provider's `up`, `down`, and `restart` do for one call, and how `ws destroy` reaches `down`. The
dispatch that makes these calls, one `Target` each, is
[provider-contract.md](../../service-orchestration/spec/provider-contract.md), Fan-out and Restart routing; the argv,
environment, and result mapping of every docker call is [compose-calls.md](./compose-calls.md). Reference locations are
paths under `src/` of the `winter-service-docker` repository at `3d3f692`.

## Domain

```rust
// crates/core/src/services/docker.rs
// How a Target selects within its scope. Whole exactly when the service segment is absent or exactly "*"
// (lifecycle.py:76-84); anything else, a literal or another glob, is Partial.
enum Selection { Whole, Partial(Vec<String>) }   // Partial: services(kind) matching the segment, declaration order

// The native startup gate's settings (Readiness gate, below).
struct Gate { timeout: Duration, interval: f64 }   // timeout: up's budget; interval: seconds, 2 unless overridden,
                                                   // any f64, NaN and inf included
```

## Flows

### Up

```text
# product:docker-targeted-lifecycle, product:docker-compose-scopes; reference: lifecycle.py:337-493, cli.py:105-133
up(call, target, env, budget)
  gate := Gate from budget and WSD_UP_POLL_INTERVAL (Readiness gate); not a number -> Err exit 1, no call
  load -> ConfigFault: configuration.md, Load failure
  services(kind) empty                     -> Ok; one note on stderr: no <scope> services declared, nothing started
                                              # checked before the prefix and the file, as in the reference
  compose_scope: NoPrefix | NoComposeFile | ComposeFileMissing
                                           -> Err exit 1, naming which; no call
  Partial([])                              -> Ok; one note on stderr: no service matched <target>, nothing started
  ownership check (compose-calls.md, Ownership): Foreign -> Err exit 1; no start
  Whole                                    -> compose up -d
  Partial(S…)                              -> compose up -d S…
  up exit != 0                             -> Err with its code; no readiness poll
  readiness gate (below)                   -> Ok, or Err exit 1 at its timeout
```

```text
effects
  Whole        compose starts every service of the scope's compose file, declared or not, an exception to
               provider-contract.md, Selection, that decision:running-environments/provider-docker/
               service-declaration-support keeps: an undeclared service is unsupported, never selected or covered,
               but compose runs its whole file (capability-limits.md, Declaration shapes); each scope has its own
               file, never the other scope's (configuration.md, SameComposeFile), so another scope's services are
               never started (product:docker-compose-scopes)
  Partial      compose starts S… and the services they depend on; compose's own output, forwarded line by line to
               stderr, names every container it creates or starts, dependencies included, and the provider's note
               names S… and the project (product:docker-targeted-lifecycle)
  repeated     compose up -d reconciles: it recreates a container whose configuration, image, or interpolated values
               changed under the freshly computed Launch environment, starts a stopped one, and leaves an unchanged
               running one alone
  failure      nothing is rolled back: containers compose started before it failed stay, and the failure's code is
               the call's; the dispatch reports what was attempted (provider-contract.md, Fan-out)
```

### Readiness gate

```text
# product:docker-health-and-logs, product:truthful-service-readiness,
# decision:running-environments/provider-docker/readiness-coverage; reference: lifecycle.py:144-208,456-493
runs inside every successful `up` call, with or without `service up --wait`; --wait is the dispatch's later and
separate check (provider-contract.md, Readiness)
settings   timeout   up's budget: the dispatch's --timeout, 120.0 s unless given (provider-contract.md, Invocation)
           interval  WSD_UP_POLL_INTERVAL seconds, else 2, read from the call's env.env, else from call.snapshot;
                     parsed as Python's float() reads it, surrounding whitespace ignored, NaN and inf accepted
           WSD_UP_TIMEOUT is not read
covered    C := services(kind) for Whole, S… for Partial: the selected declared services. A service compose starts
           only as a dependency of S…, and an undeclared service of the file, is not in C
deadline   call.host.monotonic() after `compose up` returned, plus timeout; time left = deadline - now
poll       the readiness-poll call, with no service argument; its containers are grouped by Service
           ready  stdout parses as ps output (observation-and-logs.md, ps output), and every service of C has at
                  least one container and every container of it, each replica, is ready by the State table there
           not ready, naming the first service of C that is not: one with no container ("<service>: no container"),
                  one with a container not ready (that container's Name), or "<no containers>" when stdout is not
                  ps output
           containers of services outside C are not consulted
           the poll's exit code is not consulted: stdout alone decides, as in the reference (lifecycle.py:188-195)
           a poll that cannot be started -> Err exit 1 at once (compose-calls.md, Call results)
loop       ready                      -> Ok; one note on stderr naming the project, C, and that the services
                                         compose started as dependencies were not covered
           not ready, time left <= 0  -> Err exit 1; the message names the project, the timeout, and C, then the
                                         last poll's cause: the call's code and trimmed stderr when it exited
                                         non-zero, "compose ps output could not be read" when it was not ps output,
                                         else the first service not ready (product:docker-health-and-logs: a failed
                                         observation is not a container)
           otherwise                  -> wait := time left when time left < interval, else interval, as Python's
                                         min(interval, time left); wait negative or NaN -> Err exit 1 there, after
                                         the first poll and after compose up started containers, as the reference's
                                         time.sleep raising; else sleep wait, then poll again
           the wait checks call.interrupts.pending() at most 100 ms apart; pending -> compose-calls.md, Call results
at least one poll always runs, so a budget of 0 passes only when the first poll is ready
# registered deviation, decision:running-environments/provider-docker/readiness-coverage: the reference's gate ran
# 120 s or WSD_UP_TIMEOUT and ignored the budget (cli.py:124-126; WINTER_SERVICE_TIMEOUT unread,
# modules/service/service_fan_out_service.py:47-80 of winter-workspace at b57b020); its Whole gate waited on every
# listed container, undeclared ones included, and passed while a declared service had no container; its Partial
# gate passed S… whose containers were not yet listed once any listed one was ready
```

### Down

```text
# product:docker-targeted-lifecycle, engineering:docker-resource-ownership; reference: lifecycle.py:216-329
down(call, target, env)                     # env: Observe (provider-contract.md, Invocation)
  load -> ConfigFault: configuration.md, Load failure
  compose_scope: Empty                     -> Ok; one note on stderr: no <scope> services declared, nothing stopped
  compose_scope: NoPrefix | NoComposeFile | ComposeFileMissing
                                           -> Err exit 1, naming which; no call
  Partial([])                              -> Ok; one note on stderr: no service matched <target>, nothing stopped
  ownership check (compose-calls.md, Ownership): Foreign -> Err exit 1; nothing is stopped
  Whole                                    -> compose down
                                              # runs even when the scope declares no service but has a file, since
                                              # an earlier up may have started the file's services
  Partial(S…)                              -> compose stop S…; exit != 0 -> Err with its code, rm is not run
                                              then compose rm -f S…; exit != 0 -> Err with its code
  down, stop, or rm exit != 0              -> Err with its code; nothing is retried or rolled back
```

```text
effects
  Whole        removes the project's containers, undeclared services' included, an exception to provider-contract.md,
               Selection, until service-declaration-support is made, and its default and declared networks; named
               and anonymous volumes are kept: no call of this provider passes -v, --volumes, or --rmi, and no
               action of it removes a volume (product:docker-targeted-lifecycle)
  Partial      stops and removes only the containers of S…; the project's network and every other container stay,
               so a partial target never reaches whole-project removal (engineering:docker-resource-ownership)
  idempotent   compose down of a project with no container exits 0
```

### Restart

```text
# product:docker-targeted-lifecycle; reference: restart.py:39-163
restart(call, patterns)                    # no scope environment (provider-contract.md, Restart routing)
  load -> ConfigFault: configuration.md, Load failure
  prefix ""                                -> Err exit 1; no call
  a pattern whose scope segment, the whole token when bare, holds *, ?, or [
                                           -> Err exit 1 naming each such pattern; no call
  targets := for each distinct scope segment, in pattern order, the services(kind) whose <scope>/<name> matches
             some pattern segment-wise (a bare pattern is <scope>/*), declaration order, each pair once
  targets empty                            -> Err exit 1 naming the patterns; no call
  collect, per (scope, svc), in order, before any restart:
    compose_scope(scope): NoComposeFile | ComposeFileMissing -> code 1 for the pair
    containers call for its project and svc -> its failure's code for the pair
  any collected container Foreign (compose-calls.md, Ownership)
                                           -> Err exit 1 naming each foreign project; no restart
  restart, per pair that collected containers, in order, each attempted whatever the earlier ones returned:
    no container                           -> nothing; one note on stderr naming the pair
    restart ID…                            -> its code
  exit: the largest code of either phase, Ok when it is 0
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (product:docker-targeted-lifecycle): the reference drops a wildcard-scope pattern silently when a concrete one is also
# given, and restarts the concrete one's services (restart.py:60-67); here any wildcard scope refuses the whole call
# before an effect. All-wildcard patterns were refused there too.
# registered deviation, decision:running-environments/provider-docker/reference-corrections
# (product:service-control-outcomes): the reference's max() over return codes let a signal-ended restart, a negative
# code, count as 0; here it is 256 - n (compose-calls.md, Call results)
```

```text
effects
  docker restart stops and starts each container in place, a stopped one included, with the configuration and
  environment it was created with: restart reloads no runtime value and verifies no readiness; a changed value takes
  `service up` (product:service-control-outcomes)
```

### Destroy

```text
# product:docker-targeted-lifecycle, engineering:docker-native-control
# product:running-environments/resource-provisioning/destroy-stops-services owns the stop and its failure handling
ws destroy <env>    destroy.md, Service stop
  -> down with Target { scope: <env>, service: None }: Whole, through the same compose_scope and ownership check as
     `service down <env>`; hooks/destroy-worktree.sh is not reproduced (configuration.md, System)
  a docker load failure is that down's failure, also beside other active providers: provider-contract.md, Ownership
  and Fan-out, give a provider whose `declared` failed a cell for every selected scope on down and status
  (configuration.md, Load failure)
```

destroy.md is
[../../../parallel-workspaces/environment-lifecycle/spec/destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md).
