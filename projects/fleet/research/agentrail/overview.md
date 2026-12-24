# Agentrail tests products; Factory delivers changes

**Software Factory is the direct Winter Fleet competitor.** The supplied
[`agentrail-co/agentrail` repository](https://github.com/agentrail-co/agentrail/tree/f207877fc668c0b0d698a7a669d668b20a354165)
is Agentrail Core, the self-hosted counterpart to Agentrail Cloud: it measures whether outside agents can find and use a
product. The same vendor's separate
[Software Factory](https://github.com/agentrail-co/software-factory/tree/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b)
verifies PRs from any coding agent and can run a governed issue-to-merge workflow. Its newer desktop worktree and
session code also overlaps Winter Workspace, whose distinctive unit is a **runnable environment spanning repositories**.
Factory's verify-only path is its clearest competitive entry point: a team can add independent verification without
replacing its intake, agents, or development environment. The products can also compose: Factory documents an optional
Cloud gate that tests whether an agent can use the product the PR changes
([verification and workflow surfaces](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/README.md),
[simulation gate](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/docs/agentrail-simulations.md)).

The [capability comparison](./capability-comparison.md) is the two-way inventory. The
[technical analysis](./technical-analysis.md) traces who claims work, what a gate can enforce, who can publish, and what
survives a retry.

## Two products meet at the preview

Core's local Readiness scan checks observable HTTP and MCP surfaces; passive SDKs and journey linkage explain where real
external agent interactions get stuck; controlled simulations test whether a harness completes a product scenario. The
outcomes are scores, journeys, and scenario evidence. Cloud adds hosted capabilities, including comparative PR checks on
CI-built previews, and advertises probabilistic journey linkage and managed trust controls. The specialized SDK Setup
path can produce instrumentation PRs; its per-repo publication workflow does not turn the product into a general
engineering fleet. The similarly named [agentrail.app](https://agentrail.app/) points to `oxnw/agentrail` and is
unrelated to this comparison
([Core architecture and tier split](https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/README.md#L254-L352),
[Cloud PR checks](https://agentrail.co/docs/guides/pr-checks.md),
[SDK publisher](https://github.com/agentrail-co/agentrail/blob/f207877fc668c0b0d698a7a669d668b20a354165/apps/api/src/modules/sdk-setup/publish-service.ts#L767-L907)).

## Factory governs a change; Winter coordinates the environment and the work

Factory's strongest overlap with Fleet is below the board. Its verifier binds a check to the PR head, reads policy from
the base commit, and defaults to container verification. Its full workflow adds an approval bound to the artifact and a
distinct GitHub effector. Fleet also separates execution from landing, but its day-to-day unit is a *chunk*: an operator
can group issues, express dependencies, route through a versioned graph, allocate environments on eligible runners, and
land several repositories in order with durable partial progress. Cold review, a graph's human decision, and
forge-required checks each serve a different purpose. Fleet deliberately leaves CI execution, the coding loop, and
security sandboxing to other layers; Factory brings an independent verifier into the product
([Factory verifier](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/verify/src/pipeline.ts#L232-L273),
[Factory merge authority](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/packages/effectors/src/merge.ts#L204-L233),
[Fleet delivery policy](https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/docs/deployment/delivery-policy.md),
[Fleet mission](../../charter/mission.md)).

Factory's inspected main includes per-repo worktree setup, a local terminal daemon, and searchable session history.
Workspace covers a different scale of local work: one named environment ties together worktrees, ports, resources, and
services with coordinated Git operations. Those boundaries matter in both directions. Factory has stronger direct
evidence for a desktop-first session experience and independently checking changes, while Winter's advantage is explicit
polyrepo lifecycle and delivery semantics. Factory's cross-repo change groups are **library-only** at the inspected pin;
Workspace's feature environments are operational isolation and run with caller authority, rather than serving as a
security sandbox
([Factory desktop code](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/apps/web/src/workspace/WorkspaceScreen.tsx#L1240-L1320),
[Factory wiring](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/README.md#L229-L234),
[Workspace source](https://github.com/paul-gross/winter/blob/85098ce718135dd0a330711dda74b3b706945856/README.md#L101-L126),
[Workspace mission](../../../workspace/charter/mission.md)).

## The public releases draw narrower boundaries than main

December 21, 2026 snapshot: **Blizzard v0.6.0** is the verified non-prerelease, with a Python wheel and native Winter
Hub and Runner archives for Linux musl/macOS on x86_64/ARM64. **Winter Fleet** is the current product name. Fleet's
`master` at `786d66b4` brands the UI Winter Fleet while retaining the `blizzard` Python distribution and service entry
points; the release and `master` diverge, and the remaining naming and runtime cutover is a separate plan. Fleet's
implemented Workspace adapter speaks the **legacy Python** CLI protocol. The separately inspected **Rust Workspace**
source establishes a development surface, but public stable Workspace publication and Fleet-to-Rust cutover were not
verified. The launcher's public `v0.3.0` is a different release
([Blizzard release](https://github.com/paul-gross/blizzard/releases/tag/v0.6.0),
[UI rename](https://github.com/paul-gross/blizzard/commit/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3),
[rebrand sequence](../../work/winter-rebrand/sequence.md),
[legacy adapter calls](https://github.com/paul-gross/blizzard/blob/786d66b4b6effd2e7284556c8a1411f4ac5b5ff3/src/blizzard/runner/environments/internal/winter_provider.py#L202-L280),
[Workspace milestones](../../../workspace/milestones.md),
[launcher releases](https://api.github.com/repos/c5xlabs/winter/releases)).

Fleet 0.6.0 peels to `5600658a`, while `master` was at `786d66b4`; their Git range counted two release-only and 111
`master`-only commits. Native clients shipped with 0.6.0, while the worker transition to injecting the native Runner
client is on `master`. The independent Workspace source was at `85098ce7`; no published build of it was verified. The
public release lookup for the current Workspace target returned 404, and its old source repository listed no releases.
These checks leave Workspace promotion and replacement pending verification rather than proving absence of private
builds ([0.6.0 source](https://github.com/paul-gross/blizzard/tree/5600658a521023586d1defabc669367852bb230c),
[worker cutover](https://github.com/paul-gross/blizzard/commit/1a4e834acd01882314d85d0365002dc95bc9bd19),
[Rust source](https://github.com/paul-gross/winter/tree/85098ce718135dd0a330711dda74b3b706945856),
[promotion slice](../../../workspace/delivered/rust-adoption/workspace-release/slices/17-official-promotion.md),
[current Workspace releases](https://api.github.com/repos/c5xlabs/winter-workspace/releases?per_page=5),
[old repository releases](https://api.github.com/repos/paul-gross/winter/releases?per_page=5)).

Agentrail published **Readiness CLI 0.3.1**, not a versioned release of the whole Core or Cloud stack. Factory published
**0.2.1** on GitHub and npm, with cross-platform CLI assets and a macOS installer. The `v0.3.0` tag and main's npm
example did not establish a published 0.3.0; neither tag contains the daemon and worktree/session features named as
0.4.0 additions in the main changelog. The vendor's December 16 launch describes live runs through draft PR creation and
identifies real GitHub App approval/merge as still under validation. Core's public GitHub snapshot showed **225 stars
and 27 forks**; the vendor's reported 18.4M traced sessions describe Agentrail product telemetry, with no independent
usage, market share, or Factory adoption inferred
([Core release list](https://api.github.com/repos/agentrail-co/agentrail/releases),
[CLI registry](https://registry.npmjs.org/agentrail-cli),
[Factory release](https://github.com/agentrail-co/software-factory/releases/tag/v0.2.1),
[Factory npm latest](https://registry.npmjs.org/agentrail-factory/latest),
[main changelog](https://github.com/agentrail-co/software-factory/blob/2999a3601ca01f11e90b64e8dfc4ba36087b2b6b/CHANGELOG.md#L5-L16),
[launch](https://www.agentrail.co/blog/software-factory.md),
[Core metadata](https://api.github.com/repos/agentrail-co/agentrail), [homepage](https://www.agentrail.co/)).

## Read a gap as a product decision

Following the [Fusion comparison](../fusion-ai/overview.md#reading-these-findings-honestly), there are three different
findings: **position differences**, such as Fleet delegating sandboxing or Core serving product evaluation; **schedule
differences**, such as Fleet's planned chat, mobile, and expanded harness or forge bindings; and **open decisions**,
such as whether Winter benefits from a narrowly useful verification entry point. The evidence here is pinned source and
checked-in tests, public artifacts and registry snapshot, and attributed vendor descriptions. **Source**, **main-only**,
**library-only**, **claimed**, **planned**, and **unknown** indicate different evidence; there were no runtime exercises
in this review ([Fleet milestones](../../milestones.md), [Workspace decisions](../../../workspace/decisions.md)).

## Conclusion

The strongest comparison is between two starting points for adoption. Factory asks a team to trust one reproducible
check on a change it already knows how to ship. Winter asks a team to describe enough of its system and work that
multiple changes can move without constant coordination. The next useful evidence is where those approaches meet:
whether a Winter environment can make a cross-repo first run cheaply enough to be evaluated on its own, and whether a
receipt tied to an exact change can let Fleet consume independent verification or product outcomes without taking on
either runtime.
