# Where execution ends and authority begins

Factory and Winter Fleet both keep landing authority outside the coding agent. Factory's smallest independent unit is a
verified PR head; Fleet's is a graph transition within a durable chunk, which can carry several repos and work
environments. Core/Cloud brings a third unit: the observed outcome of a product scenario. Each permits retry and
inspection, but recovering a terminal, retrying an attempt, and continuing a change through delivery are different
operations. See [overview](./overview.md) for source and release boundaries and
[capability comparison](./capability-comparison.md) for the product-level inventory.

## Claims and recovery follow the unit of work

**Factory: intake → run → steps → effects.** A versioned project policy in `.factory/` drives steps such as
risk-dependent planning, implementation, gate passes, approval, a GitHub effect, and post-merge watch. The scheduler
processes timers and an outbox and offers agent steps through the worker-claim interface; local and peer workers claim
with capacity and current grants for the offered pool, tags, provider and harness. Team serving recognizes local Unix
ownership or tailnet identity plus directory/pool policy. Claim expiry revokes that turn's authority and can offer a
stalled step again using a last exported resume bundle; superseded local work stops. The journal records commit order,
one entry per committed transaction, and event refolding can compare stored projections. Scoped API/SSE views expose
runs, gates, inbox records and pending forge merge-queue state. Effect reconciliation can retain an ambiguous result
instead of blindly reissuing the write ([workflow][factory-workflow], [scheduler][factory-scheduler],
[worker matching][factory-matching], [team serving][factory-peer], [journal][factory-journal], [refold][factory-replay],
[API][factory-api], [effect observation][factory-observe]).

**Fleet: work references → chunk → pinned graph → node turn → repository ledger.** Intake and delivery targets have
separate bindings; an operator groups dependent work and promotes it. Eligible runners pull from the Hub given project,
harness and environment fit, dependencies, urgency and capacity. The locked Hub transaction checks replay, then rejects
terminal, stale-epoch or displaced-claimant writes. The Runner owns local process/session state and queues updates for
the Hub; the worker receives lease-scoped controls and an interactive operator uses a separate authorized binding.
Planned restart records a resume intent that keeps the session/lease/epoch without spending a retry; crash recovery
distinguishes a live orphan, an exited worker and a verdict in flight. Operators also have pause, resume, requeue,
detach and takeover. These are code and recovery-contract findings; none measures outage behavior ([claim][fleet-claim],
[write fence][fleet-fence], [worker authority][fleet-workers], [recovery][fleet-recovery],
[store-and-forward test][fleet-forward]).

The Hub versions graphs, lets a chunk pin a revision, and provides explicit migration. A turn can run a harness, launch
a named shell check, execute a Hub action, or ask a human for a declared choice. Cycles, fresh or resumed sessions,
typed handoffs, and bounded escape paths are graph behavior. The packaged 0.6.0 `default-delivery` graph is **triage**,
not the advanced delivery graph: the latter composes plan, fresh plan review, build, verify, fresh code review,
pre-release and Hub landing with feedback routes. Fleet does not own what a harness does within a turn
([0.6.0 graph][fleet-default], [advanced graph][fleet-advanced], [graph migration][fleet-migration],
[artifacts][fleet-artifacts]).

**Core: product workflow/scenario → run → numbered executions → result.** A simulation runner reports spare capacity;
repository preparation, probes and opted-in connector inspection can take slots before executions. Postgres locks
eligible rows with `FOR UPDATE SKIP LOCKED`, records numbered executions with separate leases, and mints a per-attempt
provider token. The runner creates an execution workspace from a digest-qualified prepared image or an empty starting
point, runs an actual harness behind its network proxy, and records outcome and available transcript, network or browser
evidence. Large records go to blob storage; Inngest jobs provide wakeup/sweep while Postgres holds claim truth.
Heartbeats carry stage and held/lost state; expiry processing closes attempts conditionally, can reoffer work within
retry bounds, and distinguishes replay of accepted output from a first late report. The runner can drain and cleans up
owned orphan Docker resources on startup. These are repeatable evaluation attempts, not retained engineering worktrees
or a general coding-ticket queue ([claim ordering][core-claim], [transactional claims][core-run-db],
[execution leases][core-execute], [runner execution][core-run], [lease sweep][core-sweep],
[runner startup][core-start]).

## Gates bind evidence at different points

**Factory verifies the proposal and constrains the writer.** Verify-only rejects head mismatch, reads `.factory/` from
the base commit, defaults to container verification and emits a Check Run at the proposal head. Docker can run offline;
local execution is an explicit trusted alternative and the Action refuses it under `pull_request_target`. Mandatory and
advisory results are distinct. In a governed run the approval decider checks the artifact binding, eligible quorum and
contributor separation; solo GitHub wiring rechecks review state before merge. A separate effector can reconcile an
existing draft PR, then verifies current authority and live head/base to enqueue or submit an expected-head merge. The
sample flow includes human approval; main also describes fenced auto-submission modes. Verification is a separate
boundary from an agent sandbox, and post-merge verification is not application deployment. The inspected source
establishes these controls, while the [vendor launch](https://www.agentrail.co/blog/software-factory.md) reports live
exercise through draft PR only and ongoing validation of the real GitHub App approval/merge path
([verifier][factory-verify], [Check Runs][factory-check], [Action][factory-action], [gate enforcement][factory-gate],
[approval][factory-approval], [live GitHub review][factory-review], [draft effect][factory-draft],
[merge writer][factory-merge], [auto-submit status][factory-tail]).

**Fleet gates graph progress and integration.** A cold review yields a verdict, a human gate selects an outgoing choice
(first valid response wins), and a worker question supplies context; runner configuration can additionally impose a
named-node gate. These differ from forge-required status and review. Hub `land` freezes order and policy per delivery,
serializes submissions to the same effective target branch, and persists each repo's result. `merge-on-checks`, checked
fast-forward and human-merge `park` let repos take different routes. Automatic paths require check evidence by default;
the explicit no-CI option applies to a successful empty read. A pending check or review can wait, failed evidence can
route back as typed findings, and a retry preserves already-landed repositories. Hub admission and forge branch policy
constrain this path. A verification-only graph can route on named shell check exit codes and stop before landing,
without a model. The graph alone does not pin an incoming PR head, enforce a sandbox, or publish a head-scoped forge
check. A workflow that requires particular checks must guard against a `pass` with `No checks run`, which is the shell
node's result when all checks are absent or skipped
([named runner checks](https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/runner-checks.md)).
Ordered landing is neither an atomic cross-repo transaction nor an app rollout ([human controls][fleet-human],
[delivery policy][fleet-delivery], [polyrepo ledger][fleet-ledger], [graph return paths][fleet-returns],
[Fleet mission](../../charter/mission.md)).

**Core reports product outcomes and separately limits instrumentation writes.** The public Readiness Action runs the
HTTP/MCP CLI and propagates threshold/CLI status; optional PR comments need write permission. Cloud PR Checks use head
`agentrail.yml`, map scenarios and head/base builds, then compare outcomes: new failures fail, all passed succeeds,
other outcomes can be neutral, and missing config can skip. The checks do not build previews; a required merge check
depends on forge policy. The head-config input serves a different purpose from Factory's trusted-base source-code
policy. A product eval could enter a Fleet flow as independent evidence, with an explicit mapping of outcome, provenance
and enforcement, rather than implicit authority to land ([Readiness Action][core-action], [head config][core-pr-config],
[PR conclusion][core-pr-result], [preview guide](https://agentrail.co/docs/guides/pr-checks.md),
[Factory's optional Cloud gate][factory-simulation]).

The specialized **SDK Setup** flow is a human Admin-initiated fan-out, not an eval or general-purpose merge workflow. It
freezes each selected repo's plan, checks repo eligibility and applies Cloud write and capacity limits. The Cloud runner
leases one repository attempt and receives the frozen instructions plus the live default branch to clone; plan discovery
SHA and actual clone base can differ. The clone stage has separate, revoked read credentials; the publisher validates
reports and rebuilds commits against the cloned base. Deterministic rules constrain paths, selected services, file types
and recognized secrets before GitHub writes. The prompt asks for tests and deploy order, but neither is an independently
verified publication requirement. The publisher owns the branch and PR, reconciles lost responses and retries stuck
publication within a bounded window; there is no merge operation. Local mode supplies a plan and receives validated
reports, optionally with a verified PR reference. Source contracts name `agentrail setup apply`, but no matching public
CLI registration was found; `agentrail agent setup` configures skills/MCP instead. Feature flags and Cloud deployment
evidence remain distinct ([Admin routes][core-sdk-admin], [leases and assignment][core-sdk-runner],
[clone separation][core-sdk-clone], [publish filter][core-sdk-filter], [publisher][core-sdk-publisher],
[lifecycle][core-sdk-lifecycle], [instructions][core-sdk-instructions], [local reporting][core-sdk-local],
[CLI registration][core-cli-setup]).

## A worktree survives the turn; a sandbox constrains it

**Factory main** uses `factoryd` to add a real Git worktree to an admitted repo, resolve the base, and optionally apply
sparse checkout, caches and selected env-file copies. Local hooks are off by default and require consent/digest checks;
they come from the added checkout's `HEAD`, not from the verifier's trusted-base rule. Ordinary removal protects the
main checkout, dirty state and otherwise unreferenced commits. The daemon has loopback Host/write Origin and configured
bearer checks. It owns bounded PTY scrollback, a prompt queue and sequence-aware reattach: a terminal can outlast a
window, but after a daemon restart saved sessions are ended records, not live PTYs. The inspected Session Vault uses
private cached JSON plus an in-memory postings index and redacts index input; the design ADR's FTS5/Unix-socket choices
do not describe this implementation. Direct Local runs as the user. Governed Docker/SSH worker paths and the independent
verifier have separate trust boundaries ([daemon admission][factory-daemon], [hook consent][factory-hook],
[worktree create][factory-worktree], [remove][factory-remove], [PTY metadata][factory-pty],
[PTY reattach][factory-reattach], [Vault][factory-vault], [design ADR][factory-adr],
[security model][factory-security]).

**Workspace Rust source** prepares a named feature environment across configured repos; standalones remain shared and a
persisted slot assigns ports, with sub-bands for nested workspaces. It supports cross-repo fetch/pull/push/restack,
input pinning and content identity. An environment can exist before it is ready: provisioning runs dependency, resource
and data handlers by scope; optional required-service gates start/wait only for configured services. A later
`service up` does not enforce prior provisioning. Built-in Docker Compose, process-compose and tmux have separate
runtime prerequisites and can share workspace-wide services or run per environment. Handlers run with caller authority
and must be repeatable; destroy runs declared teardown before retiring services and worktrees, and stopping Compose
preserves volumes. This is operational separation of work and runtime state, not tenant confinement
([layout and Git][workspace-layout], [fingerprint][workspace-fingerprint], [provision][workspace-provision],
[services][workspace-services], [destroy][workspace-destroy]).

**Fleet allocates rather than implements that lifecycle.** `basic` uses shared Git clones and detached worktrees and has
no Workspace provisioning. The `winter` provider draws from a configured pool, refreshes shared standalones, initializes
or resets worktrees, applies repo identity/branch checks, optionally stops stale services, then provisions. Preparation
failures block acquisition; release frees the hold and cleanup is deferred to the next acquire. Starting the full app is
task-dependent. The adapter at that snapshot calls `ws init`, `ws worktrees --json`, `ws pull --standalone` and
`capabilities --json`; switching its executable to Rust does not supply that protocol. Rust has `env create`,
`inspect worktrees` and top-level Git commands; it drops the Python plugin API, external service providers and
extension-contributed provisioning and has new provider config filenames. Workspace can run independently of Fleet. The
checked-in integration test covers landing a chunk with the legacy CLI and a mock harness; it was not run for this
review ([provider factory][fleet-provider], [acquire and reset][fleet-winter], [subprocess binding][fleet-cli],
[task startup][fleet-app], [integration test][fleet-test], [Rust service config][workspace-services],
[compatibility decisions](../../../workspace/decisions.md),
[Workspace requirements](../../../workspace/requirements.md)).

**Core's execution workspace is ephemeral test input.** An optional source preparation request resolves one repo/ref,
runs setup in an image build and publishes a digest; attempts then get their own writable mounts and Docker networks.
The proxy and scoped credential gateway mediate access, and the runner captures and redacts records. The host Docker
socket trusted by the runner service is separate from container restrictions on the harness. SDK planning can annotate
dependency order and update sibling PR links, but each attempt gets one checkout. An Agentrail product workspace is a
tenancy/evidence boundary, not the prepared image or a named development environment ([prepare][core-prepare],
[run mounts][core-mounts], [runner Compose][core-compose], [dedicated-host guidance][core-host],
[SDK planner][core-sdk-plan]).

## Deployment artifacts and tests set the confidence boundary

Factory's TypeScript/Bun monorepo uses Hono, Go for network/Git tooling and Electron on desktop. Solo uses SQLite; team
uses Tailscale/Headscale peers; self-hosted paths include SQLite or Postgres with row-level security. Render defaults to
simulated execution, and hosted runtime needs a pool driver for particular native/cloud runners. Kubernetes, Temporal,
NATS and cross-repo change groups are **library-only**. CI declares native archives and Docker tests; checked-in daemon
worktree, PTY and Vault tests apply to main, whose daemon is absent from the `v0.2.1` and `v0.3.0` trees. No production
hosted topology, multi-machine reliability or later desktop release was verified ([tooling][factory-package],
[wiring and live limits][factory-tail], [hosted runtime][factory-hosted], [Render][factory-render],
[CI archives][factory-ci], [daemon tests][factory-tests], [v0.2.1 source][factory-tag-021],
[v0.3.0 source][factory-tag-030]).

Core builds from source on a single-host Docker Compose reference, with Next.js, Fastify, Postgres, Redis and Inngest;
the optional simulations profile adds gateway, registry configuration and a Docker runner. SDK Setup is default-off, can
be allowlisted, and needs GitHub App/public origin plus distinct runner wiring; the shipped default runner mode is
simulations. GitHub PR Checks require their own configured integration. Cloud's managed sandboxes, managed Rust gateway
and enterprise topology are vendor descriptions, distinct from the credential gateway in Core. CI declares CLI packing
on Node 22/24 with recorded networking and Linux checks; representative integration tests are present, but normal API
and runner unit scripts exclude them. This audit established code paths, not rollout or test results
([self-host guide][core-host], [SDK switch][core-config], [runner config][core-runner-config],
[Core/Cloud tiers][core-tiers], [CI][core-ci], [API scripts][core-api-tests], [runner scripts][core-runner-tests]).

Fleet can colocate Hub/Runner with SQLite, or use a single Hub process with Postgres and Caddy in the shared reference
deployment. Runners initiate outbound Hub requests and retain local SQLite state. Tenant-scoped auth and admin
enrollment are real; scheduling by project is not project-level least privilege. Web board and runner console are
separate, with HTTP/OpenAPI/SSE and native role clients. Fleet tracks harness-reported and estimated usage, transcripts
and telemetry/egress; Workspace's command traces and service diagnostics observe a different layer. Neither a release
artifact nor source proves multi-instance Hub HA, native Windows parity, a stable Workspace Rust release, or the
migration of Fleet's adapter. The Rust launcher, the legacy command selected in this workspace, and the independent Rust
Workspace source are distinct evidence ([Fleet deployment][fleet-deploy], [remote runner][fleet-remote],
[tenants][fleet-tenants], [Runner interfaces][fleet-doors], [spend][fleet-spend], [egress][fleet-egress],
[Workspace traces][workspace-traces],
[Workspace release API](https://api.github.com/repos/c5xlabs/winter-workspace/releases?per_page=5),
[Workspace release plan](../../../workspace/milestones.md)).

[factory-workflow]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/examples/workflows/dev.issue-to-pr.yaml#L14-L67
[factory-scheduler]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/workflow/src/scheduler.ts#L941-L979
[factory-matching]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/workflow/src/dispatch/matching.ts#L18-L72
[factory-peer]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/cli/src/up-serve-workers.ts#L1-L28
[factory-journal]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/store/src/journal.ts#L1-L58
[factory-replay]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/workflow/src/replay.ts#L1-L41
[factory-api]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/server/src/app.ts#L794-L912
[factory-observe]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/workflow/src/scheduler.ts#L457-L489
[factory-verify]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/verify/src/pipeline.ts#L232-L273
[factory-check]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/verify/src/pipeline.ts#L742-L789
[factory-action]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/action/action.yml#L63-L84
[factory-gate]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/gates/src/enforce.ts#L18-L77
[factory-approval]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/workflow/src/decide/approvals.ts#L625-L648
[factory-review]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/cli/src/up-reviews.ts#L354-L466
[factory-draft]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/effectors/src/pulls.ts#L100-L151
[factory-merge]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/effectors/src/merge.ts#L204-L325
[factory-tail]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/README.md#L229-L253
[factory-simulation]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/docs/agentrail-simulations.md
[factory-daemon]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/server.ts#L138-L199
[factory-hook]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/worktree-manager.ts#L201-L242
[factory-worktree]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/worktree-manager.ts#L329-L453
[factory-remove]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/worktree-manager.ts#L490-L536
[factory-pty]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/pty-manager.ts#L180-L243
[factory-reattach]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/pty-manager.ts#L543-L581
[factory-vault]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/session-vault.ts#L135-L205
[factory-adr]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/docs/decisions/0030-desktop-daemon-and-electron-shell.md#L100-L150
[factory-security]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/docs/security-model.md
[factory-package]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/package.json#L9-L42
[factory-hosted]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/apps/hosted/src/runtime.ts#L33-L54
[factory-render]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/render.yaml#L24-L37
[factory-ci]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/.github/workflows/ci.yml#L291-L555
[factory-tests]: https://github.com/agentrail-co/software-factory/tree/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/test
[factory-tag-021]: https://github.com/agentrail-co/software-factory/tree/ee4ef554d6d57e4e561542069845747e3af7ece8
[factory-tag-030]: https://github.com/agentrail-co/software-factory/tree/c5fdeefa8aec5bf6d1da161560bc196a22f5c756
[fleet-claim]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/hub/domain/execution/claim.py#L396-L509
[fleet-fence]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/hub/store/internal/chunk_rows.py#L512-L576
[fleet-workers]: https://github.com/paul-gross/blizzard-usage/blob/38ace4ab5b2a3d126698f60b5bae69461b3ee814/context/workers.md#L1-L31
[fleet-recovery]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/recovery.md
[fleet-forward]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/tests/component/test_store_and_forward.py
[fleet-default]: https://github.com/paul-gross/blizzard/blob/5600658a521023586d1defabc669367852bb230c/src/blizzard/hub/graphs/default/graph.yaml#L1-L30
[fleet-advanced]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/hub/graphs/advanced-development-workflow/graph.yaml
[fleet-migration]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/chunk-operations/migration.md
[fleet-artifacts]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/artifacts.md
[fleet-human]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/control-verbs.md#L306
[fleet-delivery]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/delivery-policy.md
[fleet-ledger]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/README.md#L99-L107
[fleet-returns]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/hub/graphs/advanced-development-workflow/graph.yaml#L304-L355
[fleet-provider]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/runner/environments/factory.py#L61-L109
[fleet-winter]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/runner/environments/internal/winter_provider.py#L111-L292
[fleet-cli]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/runner/environments/internal/winter_cli.py#L24-L57
[fleet-app]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/runner/harness/prompts/samples/winter/workspace-prompt.md#L3-L32
[fleet-test]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/tests/winter/test_winter_chunk_lands.py#L1-L5
[fleet-deploy]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment.md#L7-L26
[fleet-remote]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/remote-runner.md
[fleet-tenants]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/tenants.md#L90-L177
[fleet-doors]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/runner-doors.md#L55-L135
[fleet-spend]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/spend.md
[fleet-egress]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/egress.md
[workspace-layout]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/README.md#L26-L44
[workspace-fingerprint]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/inspect/fingerprint.md
[workspace-provision]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/provision.md#L6-L55
[workspace-services]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/guide/service-orchestration.md
[workspace-destroy]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/env/destroy.md#L68-L125
[workspace-traces]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/tracing.md
[core-claim]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/simulations/claim-service.ts#L11-L59
[core-run-db]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/simulations/run-repository.ts#L292-L375
[core-execute]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/simulations/execution-service.ts#L560-L644
[core-run]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/execution/execute-run.ts#L1210-L1278
[core-sweep]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/inngest/functions/simulations/lease-sweep.ts#L24-L154
[core-start]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/index.ts#L81-L95
[core-action]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/action/action.yml#L68-L118
[core-pr-config]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/pr-checks/check-file.ts#L12-L62
[core-pr-result]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/pr-checks/domain/conclusion.ts#L50-L95
[core-sdk-admin]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/routes.ts#L124-L269
[core-sdk-runner]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/runner-service.ts#L140-L371
[core-sdk-clone]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/setup/execute-setup.ts#L397-L447
[core-sdk-filter]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/domain/publish-filter.ts#L63-L194
[core-sdk-publisher]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/publish-service.ts#L674-L907
[core-sdk-lifecycle]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/lifecycle-service.ts#L64-L167
[core-sdk-instructions]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/domain/instructions.ts#L110-L182
[core-sdk-local]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/local-run-service.ts#L267-L399
[core-cli-setup]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/cli/src/program.ts#L539-L552
[core-prepare]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/prepare/prepare-repository.ts#L150-L243
[core-mounts]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/execution/run-workspace.ts#L19-L45
[core-compose]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/docker-compose.yml#L387-L449
[core-host]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/docs/self-hosting.md
[core-sdk-plan]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/domain/planner.ts#L504-L544
[core-config]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/plugins/config.ts#L598-L622
[core-runner-config]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/config.ts#L398-L413
[core-tiers]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/README.md#L331-L364
[core-ci]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/.github/workflows/ci.yml#L1-L118
[core-api-tests]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/package.json#L32-L37
[core-runner-tests]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/package.json#L20-L22
