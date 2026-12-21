# Repository and distribution specification

For `epic:winter-rebrand/repository-migration`.

## System

`product:repository-continuity`: GitHub's repository id identifies the transfer. The Fleet project id, work source id
and repository id identify three distinct records. None derives from the new GitHub slug.

| Authority                | Change boundary                                                                                                                                                                                                                         |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| GitHub owners            | Transfer and rename the existing `paul-gross/blizzard` repository to `c5xlabs/winter-fleet`. Confirm destination availability, org policy, collaborators, apps, branch rules, Actions grants, registry rights and release access.       |
| Versioned changes        | Point clone instructions, workflow references, release scripts, image metadata, workspace declarations and infra consumers at verified destinations. A merge cannot transfer ownership, grant access or change a deployed pin.          |
| Fleet and host operators | Suspend affected ingest, annotation, close and delivery writers; account for pending writes. Rebind stored records, owner-scoped credentials, checkout remotes and deployment settings. Keep affected writes fenced on partial success. |

Before transfer, pause every runner, turn off the schedules, stop new submissions and finish outstanding deliveries at
the old address. Wait for in-flight worker effects and external jobs to settle, then inspect every nonterminal or
resumable delivery for `git_commit` origins, open turns, pending submissions and partial `merged/<owner/repo>` markers.
Any dependency on the old coordinates or unresolved write postpones transfer. Then stop the runner hosts and the hub
under `decision:winter-rebrand/down-for-moves`. Do not edit historical evidence or replay landed branches. Independent
open PRs remain in the transfer inventory. After transfer start the hub with the runners still paused and the schedules
off, since the stored records are edited through it. Rebind and verify access, then start the hosts and restore the
schedules and only the temporary pauses.

## Domain

```text
transfer witness = forge origin, GitHub repository id, old and new owner/name,
                   branch tips, tag objects and peeled commits, releases and asset hashes,
                   issue and pull request ids/numbers, open state and PR heads
binding          = tenant, project id, forge id, work_source_id, repository id,
                   current slugs, revisions, credential ids, project links and overrides
work identity    = tenant + work_source_id + native issue ref
```

`engineering:forge-continuity`: compare the witness at both direct addresses across the transfer. Reject a reused slug,
missing object, id conflict or unexpected ref movement. Verify direct clone and fetch, contributor push and PR creation
on a controlled branch. Never forward a binding's credentials through a redirect.

## Interfaces

| Stored record       | Conditional edit through `winter hub`                                                        |
| ------------------- | -------------------------------------------------------------------------------------------- |
| Work source         | `source edit <id> --locator c5xlabs/winter-fleet --credential <id> --if-match <revision>`    |
| Delivery repository | `repo edit <id> --owner c5xlabs --repo winter-fleet --credential <id> --if-match <revision>` |

Use the selected tenant on each call. Verify both records and destination uniqueness before either write. Keep slugs,
project links, captured branches and checks. Re-read both revisions on interruption or conflict. Skip exact matches;
continue only from the expected old state. Never create a replacement record to resolve a collision.

On each host, keep both pauses in force and exclude concurrent workspace edits. Inventory
`winter runner workspace list --retired` and `workspace get` against the explicit host root. A seeded basic workspace
reads its repository URLs from the host store, not subsequent file edits. Match each workspace id, local repository
name, URL and base branch to its bootstrap definition and managed clone where present. Preserve subscriptions,
retirement state, branches and held worktrees.

Re-read before `winter runner workspace edit`. Change only the expected old URL in the full `repo` list, preserving all
other entries. Update any matching seed and [checkout remotes](#data) under the same pauses. Skip exact matches. A
custom URL, changed record or interrupted edit keeps starts blocked until the applicable sources agree. Verify the host
has loaded the updated record. Before reopening, exercise basic-provider acquisition with the effective record and a
disposable clone at the verified origin, away from held worktrees. Confirm the expected target branch.

```text
existing issue → same source id + ref → read original chunk; live duplicate ingest → 409, existing holder
new issue      → resolve through new locator → ingest once → record holder; repeat reconciliation reads it
open PR        → verified repository + PR number → same head, direct browse URL and check results
```

Match prior history before ingest, including terminal holders outside the live conflict rule. An uncertain write
requires reconciliation. Resolve current links from verified coordinates; retain historical URLs in evidence. Require
destination access to issues, labels, contents, PRs, checks, statuses and Actions as used. A read probe alone cannot
prove write authority. Exercise writes on controlled records before releasing automation.

## Flows

`product:release-origin`, `engineering:artifact-provenance`: use `epic:fleet-cli-release` outputs under
`engineering:platform/release-automation/release-asset-layout` and `decision:platform/component-install/release-source`.

Recheck the transfer gate of the
[public Blizzard handoff](../../../delivered/fleet-cli-release/spec.md#operator-handoff) immediately before transfer.

```text
local rehearsal → staged role packages, wheel and image from one revision; no destination upload
publisher switch, before the first new tag → publisher in fleet-cli-release.toml, which the inventory and requirements
  scripts read; image ghcr.io/c5xlabs/winter-fleet-hub in .github/workflows/release.yml and push.yml; the default lookup
  in scripts/verify-release.sh and release_set.py; the Compose image default in packaging/docker/compose.yaml and
  .env.example, and docs/install.md, upgrade.md, verifying.md and ci.md
  # examples naming a release before transfer (docs/rollback.md, upgrade.md, versioning.md) keep its original image
  # the :latest default resolves once the first stable release at the new origin publishes
a 0.7 patch after transfer → the same switch on release/0.7, with the scripts that accept both publishers, before its tag
first release after transfer → c5xlabs/winter-fleet, new v{version} tag → exact commit
  role archives → separate winter-hub and winter-runner archives + .sha256 per target
  scripts/release-inventory.sh → wheel, hashed requirements, image digest reference, SHA256SUMS
  separate fresh homes, no release overrides → winter install hub <version> | winter install runner <version>
  explicit selection for each installed role → winter <role> --version and --help
  deployed selection → deploy/release.env image digest + matching host wheel and dependency hashes
```

Under `decision:release-policy-baseline` the maintainer tags a candidate first. Verify the build attestation of each
published asset against the tagged source independently of the installer's checksum check. The fleet can run the
verified candidate during its bake; stable promotion follows the existing release rules from the same commit, changing
only the version. Do not wait for stable promotion to start the candidate's fleet trial.

Extend the [distribution-aware inventory and verifier](../../../delivered/winter-rebrand/python-package/spec.md#flows)
together for the new origin. Reject tags before `v0.2.0-rc.2` before any network lookup. After transfer look up tags and
downloads at the new address, but use the tagged root marker to verify original attestations, wheel URLs and images:

```text
absent on a verified complete tree → Blizzard, original inventory without client assets
schema 1 → Blizzard, original inventory plus both clients
schema 2 → renamed distribution plus both clients; require the recorded publisher for that cut
           paul-gross/blizzard before transfer, c5xlabs/winter-fleet on new cuts after transfer
unknown schema, missing evidence or incomplete tree → fail
# image = ghcr.io/{publisher}-hub: paul-gross/blizzard-hub for Blizzard tags; scripts/verify-release.sh drops its
# fixed IMAGE_REPO
```

Keep both roles' archives and sidecars for all four targets in the exact set, alongside the renamed wheel, requirement
files, image reference, SBOMs, checksums and applicable compatibility reports. Match the hashed project line to the
actual distribution and release URL. Reject missing, extra, duplicate or mismatched files. Local verification consumes
staged files and fixture metadata; only published verification establishes provenance.

Use the [package identity](../../../delivered/winter-rebrand/python-package/spec.md#system) under
`decision:winter-rebrand/python-names`. Compare archive checksums, role, target, handoff, executable version, wheel
metadata, image revision and multi-arch index digest to the tag's build record. A `v{X.Y.Z}-rc.{N}` tag's wheel and
image report `{X.Y.Z}rc{N}`, keeping `N`. Resolve any deployment repository's `BLIZZARD_HUB_IMAGE` hold, kept under
`decision:winter-rebrand/infra-names`, before accepting the effective pin. Missing artifacts, failed installs or mixed
revisions leave the prior pin in force. Never substitute latest, retag, rebuild or append to old releases. Retain
verified prior bytes and digest-addressed image access independent of redirects and old-owner grants.

The infrastructure updater checks the signing workflow as well as the digest. Bind each new image,
`ghcr.io/c5xlabs/winter-fleet-hub` under `decision:winter-rebrand/hub-image`, to the `c5xlabs/winter-fleet` release
workflow and tag, or the corresponding commit for a development build. Keep the prior digest paired with its original
verified signer for recovery. A redirect, a matching tag on another owner or a failed signature check never authorizes
deployment. Prepare each pin as a reviewed, unmerged change to the deployment repository's `deploy/release.env`; a
merged pin ships with any later `scripts/deploy.sh`, so only the cutover window merges and deploys it. Before transfer,
pull the recorded prior digest through the recovery access path and verify its real cosign signature against the
original workflow and issuer. Retain the digest, verification result and recovery inputs; an unavailable registry or
verifier postpones transfer.

## Data

`product:companion-references`, `engineering:reference-inventory`: each row records current URL, destination, move or
retain, owner, versioned references, operator actions and remaining redirect or access dependency. Every companion moves
under `decision:winter-rebrand/companion-names`. The [transfer inventory](./research/transfer-inventory/inventory.md)
holds what a reading of the live repositories and hosts found.

| Current repository   | Destination              | References to reconcile                                                                               |
| -------------------- | ------------------------ | ----------------------------------------------------------------------------------------------------- |
| `blizzard-infra`     | `winter-fleet-infra`     | Private checkout declaration, deployment scripts, registry access, image holds and operational graphs |
| `blizzard-mock`      | `winter-fleet-mock`      | Fixture remotes, sibling paths, provisioning and CI checkout permissions                              |
| `blizzard-context`   | `winter-fleet-context`   | Project and extension URLs in `.winter/config.toml`, bindings and installed guidance                  |
| `blizzard-usage`     | `winter-fleet-usage`     | Project and extension URLs in `.winter/config.toml`, bindings and installed guidance                  |
| `blizzard-workspace` | `winter-fleet-workspace` | Bootstrap, repository list, local overrides, source checkouts, worktrees and work sources             |

Resolve a clean environment without redirects. For existing clones match the common Git directory and expected
fetch/push URLs once. Preserve local names, changes, branches and tracking refs. Skip matching URLs; report custom
remotes, inaccessible dependencies and pending owner actions instead of recloning or changing upstreams. Under
`decision:shared-context-governance`, resolve the application entry point through the installed extension to its
conventions, architecture and verification pages before dropping any original context source.
