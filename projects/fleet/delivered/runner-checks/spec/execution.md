# Shell attempts

## Interfaces

```python
# POST /api/fleet/chunks/{chunk_id}/check-plan — engineering:selection-snapshot
class PlanRequest(BaseModel):
    route_token: str
    lease_id: str
    epoch: int
    from_node_id: str

class Candidate(Definition):  # definitions.md
    target: RepositoryTarget | None    # wire.queue; None = project workspace
    origins: list[str]                # credential-free clone URLs from configured forge; [] only for workspace
    repository_name: str | None        # configured name at selection, null iff workspace

class Plan(BaseModel):
    project_id: str
    candidates: list[Candidate]
    timeout_seconds: int
```

```text
strict shell fence (plans and fresh completions, independent of legacy token warn/off settings):
  require tenant and authenticated runner, nonempty route_token and lease_id; under chunk lock re-read
  live route, verify holder and token, current graph/node and epoch, accepted lease ID and owning runner
  any mismatch → no plan, no branch capture, no movement, no asset
  401/403 principal/token; 404 unknown chunk; 409 stale-check-attempt; 500 unreadable-check-config
  errors: registered ProblemDetails {type, title, status, detail, instance}; declare each operation/status pair
    no commands or tokens in diagnostics
  200 Plan, Cache-Control: no-store; scope derived from chunk only
  hub domain: join from definitions.md → effective maps → for each distinct requested slug in first-use order
    emit matching active linked repos sorted by (repository_slug, repository_id), then project match
    RepositoryTarget.base_branch = chunk_repository_targets row for this chunk and repository
    if newly linked and uncaptured: under chunk lock capture link branch else repository branch
      through existing target writer before returning plan; use winning row on contention
    refresh definitions and active membership, never overwrite a captured branch on retry or revisit
  timeout_seconds = node.checks_timeout or 600
  runner: one successful plan read per attempt before any launch; no reread after first launch
```

## Domain

```python
# engineering:workspace-binding — extend IWorkspaceProvider in Basic and Winter
@dataclass(frozen=True)
class CheckTarget:
    worktree: WorktreeTarget
    origins: tuple[str, ...]

def check_root(environment_id: str, target: CheckTarget | None) -> Path: ...
def changed(environment_id: str, target: CheckTarget) -> bool: ...
def run_check(environment_id: str, target: CheckTarget | None, command: str,
              timeout_seconds: int, cancel: Cancellation) -> CapturedExit: ...
```

| Adapter input                                                 | Resolution or refusal                                                                         |
| ------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Route binding                                                 | primary held environment (first claimed ID); verify local ownership and project workspace     |
| Workspace                                                     | canonical acquired `workdir`, not provider `spawn_root()`                                     |
| Repository                                                    | match exactly one `repos(env)` binding by full configured clone origin                        |
| Directory                                                     | resolve relative binding under root; require directory, matching Git worktree root and origin |
| Changed check                                                 | resolve local `refs/remotes/origin/<base_branch>` to commit; no fetch/reset on node entry     |
| Missing, ambiguous, escaped, replaced or inaccessible binding | abort attempt with target and cause                                                           |

```text
engineering:workspace-binding
  derive permitted HTTPS/SSH origins from configured forge clone endpoints plus owner and repository;
    never use an API hostname guess, a local alias or owner/repository alone
  normalize scp syntax to SSH, lowercase hostname, expand default ports, strip userinfo and trailing .git;
    compare transport, host, port and full path including forge prefix against permitted origins
  require matching live Git origin at preflight and immediately before spawn; unknown origin → fail closed

engineering:effective-base
  snapshot once per relevant repo before launching any command, under exclusive environment ownership
  verify HEAD and base as commits, reject indeterminate shallow ancestry
  git rev-list --max-count=1 <base_oid>..HEAD → nonempty qualifies
  git status --porcelain=v1 -z --untracked-files=normal --ignore-submodules=none → nonempty qualifies
  disable untracked cache and fsmonitor for status; require exit zero AND empty stderr
  unreadable subtree warning even with exit zero, failed Git operation or incomplete output → attempt failure
  never parse localized prose or convert inspection errors into clean status
  retain workspace and always entries without Git comparison; retain changed iff either predicate true
  revalidate bound directory before each spawn, never recompute selection mid-plan
```

## Flows

```text
claim / next envelope / restart → dispatch on runner mode before session, subscription and judgement preparation
  shell → mint fenced lease with null session/model/harness; heartbeat throughout (lease protocol below)
  same-route edges reuse the held environment; no clean, provision, reacquire or push between nodes
  migrations follow report.md handoff guard; never treat a fresh checkout as a continuation
  missing prior binding on recovery → hold and escalate through binding recovery, never synthesize a fresh handoff
  get Plan → preflight targets/change states → sequential run_check → report.md → submit
  setup/inspection/spawn/read failure → stop, target + stage + cause in attempt diagnostics
    existing bounded runner retry with fresh lease/epoch and plan; exhausted → escalate
  cancel/lost ownership → cancel token, terminate active group, discard pending launches, no success submission
```

```text
engineering:failure-boundary / engineering:bounded-capture
  noninteractive /bin/sh -c <definition.command> in resolved cwd, normal workspace tool environment
  no route tokens, hub auth, agent submission credentials or stdin
  dedicated single-threaded Linux supervisor per attempt: set PR_SET_CHILD_SUBREAPER before spawn
  launch shell in new group; supervise via pidfds, runner control-pipe EOF cancels even on runner crash
  monotonic deadline = spawn + timeout_seconds; concurrently drain stdout and stderr in fixed-size chunks
  stream state = (last 8192 bytes, truncated); append suffix, OR truncated with combined length > 8192
  deadline includes pipe drain; on expiry terminate group; after 2s SIGKILL survivors
  on all exits reap shell, enumerate direct children via /proc/self/task/<tid>/children, kill via pidfd,
    reap and repeat through adopted descendants (including setsid) until waitpid reports ECHILD
  drain pipes during cleanup; cap cleanup at 5s beyond grace, close remaining descriptors
  unprovable cleanup → quarantine binding, fail attempt; no further launches until cleanup proven
  require subreaper, procfs and pidfd support to advertise shell; never weaken cleanup to group-only
  cancellation/read failure uses same cleanup; check ownership before starting next command
  normal exit → signed subprocess return code (negative signal); timeout → null code and timed_out=true
  no raw stream tee, transcript, command echo or full temporary file; encode tails per report.md
```

## Lease protocol

```text
runner Alembic: shell_attempt_events(runner_id, lease_id, kind, at, supervisor_pid?, boot_id?, start_ticks?)
  PK (runner_id, lease_id, kind); append once; ordinary lease closure wins over all phases
  derive phase from events + pending_submission_lease_ids, never from agent pid/session
  mint transaction: lease + lease.minted outbound + waiting event
  OutboundDrain: flush preceding facts, send each shell mint alone and block later seqs until durable ack
    a lost response retries that mint before any later fact can advance the hub watermark
    atomically record disposition with local mint ack by seq
    transport failure → retain FIFO, wait; rejected seq → denied or route_ended event, no plan
    accepted or already_applied → admitted; plan endpoint still checks current accepted mint and holder
  ADVANCE and restart process rejection before normal lease handling, idempotently by lease ID:
    route_ended → durably close superseded lease, reconcile held binding against current ownership, no retry
    denied → durably fail attempt once, consume bounded retry, escalate on exhaustion
    resume interrupted disposition from rejection event; never reacquire or launch on rejected lease
    Attempt retry dispatch by prior mode before agent preparation: shell → sessionless mint with fresh
      epoch on same binding, restart at waiting and fetch a fresh plan only after confirmed admission
  ADVANCE admitted → check-plan; transient transport/5xx → bounded attempt failure; 403/409 →
    reconcile binding/ownership, no execution; other definitive errors → fail attempt with diagnostics
  fork supervisor behind start barrier; persist running(pid,boot_id,start_ticks) before releasing barrier
    one supervisor per attempt, launches one child group per command, resets capture and deadline each time
    runner alone owns control writer; pipe EOF before start exits without executing
  ADVANCE running → poll IPC without blocking loop; heartbeat on normal cadence while responsive
  final capture → transaction enqueue completion.submitted + submitted event; only then retire supervisor
  ADVANCE submitted → Drain exclusively; pending submission takes precedence over reap or retry
```

```text
REAP / recovery (engineering:failure-boundary)
  waiting/admitted → no unspawned-agent reap; resume drain or request under live binding
  running → check supervisor identity and independent liveness; runner restart closes control writer
    redundant start forbidden; on owner loss wait for supervisor's cleanup confirmation before bounded retry
    supervisor writes fsynced cleanup receipt under lease scratch after ECHILD, before reporting final capture
    absent receipt + dead supervisor → quarantine and escalate; no blind reuse
    crash before durable submission → interrupted attempt, not a delivery retry; next attempt uses new epoch
  submitted → resume outbound drain even after process exit; never invoke agent exit parsing
  cancel, supersession or closure → revoke barrier/control; wait for cleanup before freeing environment
  downgrade: drain active shell leases before dropping shell events; no change to existing lease records
```
