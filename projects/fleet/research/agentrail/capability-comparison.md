# Agentrail and Winter, capability by capability

A two-way inventory. [Overview](./overview.md) establishes the product boundaries and release evidence;
[technical analysis](./technical-analysis.md) follows the execution and authority behind these capabilities. Winter
columns describe the Fleet `master` snapshot at `786d66b4` and the separately pinned Rust Workspace source unless
qualified; published Fleet 0.6.0, the legacy Python adapter, and planning milestones are distinct. Factory's desktop
controls below are **main-only**. Cloud feature claims refer to vendor documentation.

## Where each product has leverage

| Capability                           | Agentrail Software Factory                                                                                                                                                                                                                                                                                              | Winter Fleet and Workspace                                                                                                                                                                                                                                                                                                                             | Agentrail Core / Cloud                                                                                                                                                                                                                                       |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| First useful result                  | [Verify-only CLI/Action][factory-verify] attaches to existing PRs; the full factory is optional.                                                                                                                                                                                                                        | Fleet requires a source, runner, target, and graph to run work. Workspace can independently produce a [local provisioned environment][workspace-start]; Fleet is optional.                                                                                                                                                                             | [`agentrail check`][core-cli] scans a URL locally without an account; hosted organization setup adds integration, team, and eval surfaces.                                                                                                                   |
| Work intake and scheduling           | [Workflows][factory-flow] take issue/PR and integration events, track runs, and fan out work or gates. Workers claim eligible work by capacity.                                                                                                                                                                         | [Marshalling][fleet-marshalling] groups work into chunks, names dependencies, and promotes ready items. [Placement][fleet-placement] considers priority, workspace and harness fit, and capacity. GitHub/Enterprise and built-in Hub work items; Workspace does not own intake.                                                                        | [Workflows/scenarios][core-evals] describe product jobs. Run now, schedules, API batches, and preview checks feed evaluation; SDK Setup fans out only instrumentation work.                                                                                  |
| Verification and review              | [Base-policy verifier][factory-verify], container-default execution, and advisory vs mandatory results. Governed [approval][factory-approve] binds current evidence and eligible reviewers to the artifact, with GitHub recheck in solo wiring.                                                                         | [Versioned graph][fleet-graph] routes model reviews, shell steps and human choices; Hub observes forge checks/reviews for landing. No equivalent standalone trusted-base verifier established.                                                                                                                                                         | [Readiness Action][core-action] scores reachable surfaces; [PR Checks][core-pr] compare product-job outcomes on previews. SDK setup's automated publication policy limits its changes; test prompts are guidance.                                            |
| Code landing and deployment          | [Separate effector][factory-merge] can draft a PR, merge an expected head, or submit to a forge merge queue. Observes outcomes and can verify post-merge; real GitHub App merge was still being validated per vendor.                                                                                                   | Hub [lands][fleet-land] via merge-on-checks, checked fast-forward, or PR park. Durable ledger and order cover multiple repositories; application deployment is a different concern.                                                                                                                                                                    | [SDK publisher][core-publish] opens/updates individual instrumentation PRs, without a merge path. Preview builds and required checks are owned by the customer's CI and forge settings.                                                                      |
| Working copy and service lifecycle   | [Main-only worktree manager][factory-local] does per-repo worktrees, sparse checkout, caches, selected env-file copy and consented hooks. [Cross-repo change groups][factory-ecosystem] are library-only, with no comparable wired polyrepo service lifecycle found.                                                    | Workspace groups [worktrees and scoped ports][workspace-git], coordinates Git, and manages [provisioning][workspace-provision] and [services][workspace-services]. Fleet's basic provider allocates Git worktrees; the legacy Winter adapter provides named environment slots.                                                                         | [Prepared images][core-prep] may include one repo/ref plus setup. SDK planner orders related PRs; these flows do not expose a shared polyrepo worktree/service environment.                                                                                  |
| Execution and isolation              | [Governed sandboxes][factory-ecosystem] and verifier containers separate execution and authority. Main's desktop Direct Local sessions run as the user, outside those guarantees.                                                                                                                                       | [Trusted runners][fleet-trust] run under operator-managed host isolation. Workspace separates ports, worktrees, resources and processes operationally, with caller permissions.                                                                                                                                                                        | [Simulation profile][core-host] uses disposable Docker runs and a credential gateway. The runner service has the host Docker socket; a dedicated host is documented, not enforced tenancy.                                                                   |
| Developer and human control          | CLI, web approval inbox, gate evidence, and Config Studio; released Mac installer; [main-only terminal, worktree and Session Vault][factory-ui] surfaces. iOS approvals are described as TestFlight, with features in preview.                                                                                          | Fleet [Hub board][fleet-board], CLI, and runner console expose status, answers, gates and [same-session takeover][fleet-takeover]; Workspace [terminal dashboard][workspace-dashboard] and projected harness context support day-to-day development. Chat and native mobile are planned.                                                               | Web analytics and scenario controls, CLI and scoped MCP/Customer API; organization Admins/Members share product context. No native Core desktop or engineering approval inbox established ([CLI][core-cli], [roles][core-roles]).                            |
| Observability and ongoing work       | [Journal and replay][factory-journal], run/gate evidence, approval inbox, scoped SSE, spend and status support diagnosis of delivery.                                                                                                                                                                                   | Hub [analytics][fleet-analytics], transcripts, tracing, fact egress and budget pacing; [Gardening][fleet-gardening] has versioned cadences, persistent findings and reviewed proposals. Workspace reports local status/logs and command tracing.                                                                                                       | [Journeys][core-journeys] report external agent behavior; [execution records][core-executions] show scenario outcomes, traces and spend. Recommendations guide describes recurring failures and rechecks.                                                    |
| Harness, forge and team integration  | [Ecosystem][factory-ecosystem] lists Claude Code, Codex, Gemini CLI, OpenCode, Pi, ACP; GitHub in solo, team/hosted channels include Slack, Linear, alert sources and webhooks. Other forge adapters do not establish solo parity.                                                                                      | Fleet currently [binds][fleet-projects] Claude Code and OpenCode with version/feature boundaries, GitHub, OAuth/OIDC, HTTP API/SSE; [Workspace projections][workspace-setup] for Claude Code, Codex, OpenCode are local setup, not Fleet harness support.                                                                                              | [Harness catalog][core-host] is for evaluations; CLI setup targets installed Claude Code, Codex and Cursor, generic MCP also works. [GitHub/Linear][core-setup] and JS/Python/Go SDKs integrate product data; connectors do not establish coding assignment. |
| Packaging, operator cost and license | Apache-2.0. [0.2.1 release][factory-release] covers Linux, macOS and Windows CLI targets, plus signed/notarized Apple Silicon macOS installer. Local Windows gate isolation unavailable; Docker or WSL documented. Solo SQLite, tailnet team workers, self-hosted SQLite/Postgres; no distinct Factory paid plan found. | Fleet is [FSL-1.1-ALv2][fleet-license]: internal use allowed, competing commercial use restricted, Apache 2.0 grant after two years per version. [0.6.0 assets][fleet-release] verified; self-hosted wheel or Compose, no public price established. [Workspace release status][workspace-milestones] is separate; Rust support by provider/OS is open. | Apache-2.0 Core, CLI and Action; [0.3.1 CLI][core-registry] requires Node ≥22.12. Core [builds from source][core-host] for single-host Linux, Docker Desktop for evaluation. Cloud [pricing][core-price] is a separate vendor offering.                      |

## What Factory exposes that Winter does not

**Verify before adopting orchestration.** Factory can take an existing PR and produce structured, head-scoped evidence
against policy from its base. Fleet can also orchestrate independent verification: submit the PR as work, run
operator-configured shell checks and optionally a fresh review, then stop without landing. Shell command exit codes
route the graph without relying on the author's agent. The workflow still needs to bind execution to the exact PR head,
ensure required checks actually ran, and supply any sandbox and GitHub Check Run reporting it needs. The reviewed Fleet
source does not establish Factory's ready-made PR entry point or its trusted-base policy and head-scoped reporting
contract. Whether to package that entry point without replacing CI is an **open product decision**
([Factory verifier][factory-verify], [Fleet named runner checks][fleet-runner-checks]).

**A more direct session and integration surface.** On main, Factory brings worktree creation, PTY reattachment, launch
mode and session search into one desktop workspace. Winter has a capable terminal dashboard, responsive browser board
and same-session takeover for held Fleet work, but the inspected surfaces do not establish an equivalent desktop session
vault. Fleet's planned chat/mobile and broader bindings are **schedule differences**; a local session vault and an
optional first-run integration with existing worktrees are separate questions. Factory's TestFlight, adapter presence,
and main source should not be compared as released equivalents to those plans ([Factory desktop][factory-ui],
[Factory ecosystem][factory-ecosystem], [Fleet milestones](../../milestones.md),
[Workspace dashboard][workspace-dashboard]).

**Outside-in results are a separate product strength.** Core/Cloud answers whether agents discover the right surface,
complete a scenario, and succeed across app changes. It combines local/readiness CI, passive telemetry, and controlled
evaluation; its Admin/Member model, APIs and UI are built for that work. The December 21
[Cloud price listing][core-price] advertises Free with unlimited seats, 1M events, 5,000 journeys and 10 managed evals
per UTC month, then PAYG at $0.002/journey and $1/managed eval above the respective thresholds. It excludes BYOK, PR
checks/rechecks and certain other runs from the eval count; event overage is unclear. Active trust controls and a hosted
gateway are marketed as paid, enterprise BYOC/private VPC is claimed, and Databricks marketplace availability was
planned for January 2027. Core carries operator compute and provider costs even without a subscription. Winter lacks
this eval and telemetry suite by **position**; the optional Factory gate is the relevant bridge
([tier split][core-tiers], [Factory simulation gate][factory-simulation]).

The data behind the two Agentrail surfaces is different. Core's passive SDKs export observations of agent interactions;
Core links by proof rules and Cloud advertises inferred linkage alongside proven and ambiguous results. Controlled
executions separately track observed success, attempts, transcripts, timing and spend, with network or browser evidence
where captured. This is product QA and agent experience telemetry. Factory's run records and Fleet's event, transcript
and usage lanes are diagnostics for delivery; Workspace command spans and service logs are local environment diagnostics
([Core tiers][core-tiers], [Journeys][core-journeys], [Executions][core-executions], [Factory journal][factory-journal],
[Fleet analytics][fleet-analytics], [Workspace services][workspace-services]).

## What Winter coordinates that Factory does not establish

**One change can span a system.** Workspace's named environment, multi-repo Git, scoped ports, dependencies, resources
and seed data are operational primitives, not just a set of agent checkouts. Fleet can marshal related issues into one
chunk, claim one or more environments where configured, and preserve each repository's landing result on retry.
Factory's main desktop worktrees and workflow fan-out matter for parallel work; its multi-repo library does not
establish this working topology. Core's SDK setup predicts repo order and links sibling PRs, leaving application
deployment and ordering to the operator. None of these flows establishes an atomic cross-repo transaction
([Workspace Git][workspace-git], [Workspace provision][workspace-provision], [Fleet placement][fleet-placement],
[Fleet landing][fleet-land], [Factory wiring][factory-ecosystem], [SDK dependency plan][core-sdk-plan]).

**Policy is a graph over a durable operation.** Fleet pins graph versions and gives a chunk explicit retry, escape,
review, session and human-interaction paths, with deployment topology and authority separate from the coding
methodology. Its recovery contract covers held sessions and runner-side state; its Gardening work targets sources on a
cadence and carries findings into approved work. Factory also has durable workflow state, resumable attempts and review
policy; the difference is scope and the unit being recovered. A Factory desktop PTY reattach, an exported worker resume
bundle and a Fleet chunk continuation have different semantics ([Fleet graph][fleet-graph],
[Fleet recovery][fleet-recovery], [Gardening][fleet-gardening], [Factory workflow][factory-flow],
[Factory desktop PTY][factory-pty]).

Workspace's [pinned source license][workspace-license] is also FSL-1.1-ALv2. Its
[provider support decision][workspace-platforms] is open: Linux/macOS CLI targets do not establish parity across
services. For example, the Rust service guide sets a process-compose version floor and documents Linux-only tmux process
signaling for stop/restart/retry. Neither the launcher's published release nor the working legacy adapter establishes
Rust Workspace release compatibility ([provider prerequisites and behavior][workspace-service-limits],
[Workspace milestones][workspace-milestones]).

## Questions the comparison earns

- **Verify-only entry point:** Can a team get useful independent evidence against one existing PR before installing a
  runner or adopting Fleet intake? Is the useful unit a check result, an existing CI integration, or an evidence view
  with head, policy provenance and failure detail? Which executor would remain responsible for the check?
- **Receipt for an external product gate:** Could Fleet consume a product-eval result as a receipt tied to the exact
  repo/head(s), preview identity, scenario and policy version, and base comparison? How would it represent skipped,
  unavailable, stale, inconclusive and advisory results, especially on a partially landed polyrepo change? Factory's
  [optional Cloud gate][factory-simulation] establishes the integration idea, not the answer to those policy questions.
- **Workspace first run:** On a representative two-repo project, what setup and verification are required to create,
  provision and run two environments with non-colliding state, hand one off, and recover after a failed provision? Where
  does the Rust onboarding pay off relative to adding one Factory worktree, and which legacy settings obstruct that
  first result ([Workspace quickstart][workspace-start], [migration decisions](../../../workspace/decisions.md))?
- **Evidence still needed:** Which desktop controls are present in the next published Factory release? Which governed
  trust paths have been exercised with a real GitHub App and remote workers? What stable Rust Workspace release and
  adapter verification would establish that a Fleet deployment can use the new CLI end to end?

[factory-verify]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/verify/src/pipeline.ts#L232-L273
[fleet-runner-checks]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/runner-checks.md
[factory-flow]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/examples/workflows/dev.issue-to-pr.yaml#L14-L67
[factory-approve]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/workflow/src/decide/approvals.ts#L625-L648
[factory-merge]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/effectors/src/merge.ts#L204-L325
[factory-local]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/worktree-manager.ts#L329-L453
[factory-ecosystem]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/README.md#L173-L253
[factory-ui]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/README.md
[factory-pty]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/daemon/src/pty-manager.ts#L180-L243
[factory-journal]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/store/src/journal.ts#L1-L58
[factory-release]: https://github.com/agentrail-co/software-factory/releases/tag/v0.2.1
[factory-simulation]: https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/docs/agentrail-simulations.md
[fleet-marshalling]: https://github.com/paul-gross/blizzard-usage/blob/38ace4ab5b2a3d126698f60b5bae69461b3ee814/context/workflows/marshalling.md#L16-L98
[fleet-placement]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/chunk-operations/placement.md
[fleet-graph]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/hub/graphs/advanced-development-workflow/graph.yaml
[fleet-land]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/delivery-policy.md
[fleet-trust]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/tenants.md#L90-L177
[fleet-board]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/board.md
[fleet-takeover]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/chunk-operations/takeover.md
[fleet-analytics]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/analytics.md
[fleet-gardening]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/findings-and-proposals.md
[fleet-projects]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/projects.md#L212-L268
[fleet-license]: https://github.com/paul-gross/blizzard/blob/5600658a521023586d1defabc669367852bb230c/LICENSE
[fleet-release]: https://github.com/paul-gross/blizzard/releases/tag/v0.6.0
[fleet-recovery]: https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/recovery.md
[workspace-start]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/README.md#L69-L126
[workspace-git]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/env/create.md#L6-L58
[workspace-provision]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/provision.md#L6-L55
[workspace-services]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/guide/service-orchestration.md#L6-L31
[workspace-dashboard]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/dashboard.md#L94-L184
[workspace-setup]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/setup.md#L13-L77
[workspace-milestones]: ../../../workspace/milestones.md
[workspace-license]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/LICENSE
[workspace-platforms]: ../../../workspace/decisions.md#provider-platform-support-decisionsupported-systems
[workspace-service-limits]: https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/crates/core/topics/guide/service-orchestration.md#L170-L253
[core-cli]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/cli/README.md
[core-evals]: https://agentrail.co/docs/api-reference/quickstart.md
[core-action]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/action/README.md
[core-pr]: https://agentrail.co/docs/guides/pr-checks.md
[core-publish]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/publish-service.ts#L767-L907
[core-prep]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/simulation-runner/src/prepare/prepare-repository.ts#L150-L243
[core-host]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/docs/self-hosting.md
[core-roles]: https://agentrail.co/docs/guides/people-and-roles.md
[core-journeys]: https://agentrail.co/docs/guides/journeys.md
[core-executions]: https://agentrail.co/docs/guides/executions.md
[core-setup]: https://agentrail.co/docs/guides/setup.md
[core-registry]: https://registry.npmjs.org/agentrail-cli
[core-price]: https://www.agentrail.co/pricing
[core-tiers]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/README.md#L331-L364
[core-sdk-plan]: https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/domain/planner.ts#L504-L544
