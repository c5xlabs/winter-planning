# Milestones

Where the fleet is headed, as destinations in the operator's work, in the order they are meant to be reached. Each
milestone names the epics needed to reach it; each epic's own status is the truth, so this is a plan, not a status
board. Once a milestone is reached, it moves to the [delivered ledger](./delivered.md); an evergreen one always stays.

## Winter migration (milestone:winter-migration)

Operate an existing Blizzard installation as **Winter Fleet**. Agents use `winter hub` and `winter runner` before and
after the services change names, and operators keep their runners and work history.

| Epic                                       | Status      |
| ------------------------------------------ | ----------- |
| `epic:cli-context`                         | delivered   |
| `epic:fleet-cli-release`                   | delivered   |
| `epic:winter-rebrand/client-adoption`      | delivered   |
| `epic:winter-rebrand/product-identity`     | delivered   |
| `epic:winter-rebrand/python-package`       | delivered   |
| `epic:winter-rebrand/service-runtime`      | delivered   |
| `epic:winter-rebrand/repository-migration` | delivered   |
| `epic:winter-rebrand/fleet-cutover`        | in-progress |
| `epic:winter-rebrand/trace-names`          | ready       |

## Autonomy (milestone:autonomy)

Leave the fleet to run itself: it keeps its own schedule and reaches first for what is most urgent. An assistant the
operator already uses, such as Grok Bot, oversees the whole factory, while the fleet's own agents each hold one standing
role alone, such as approving what gardening proposes. Each of them has only the access it was given, and none of it
waits on the operator.

| Epic                   | Status      |
| ---------------------- | ----------- |
| `epic:cadence`         | delivered   |
| `epic:urgency`         | delivered   |
| `epic:access-model`    | in-progress |
| `epic:access-keys`     | ready       |
| `epic:mcp-server`      | ready       |
| `epic:agent-access`    | in-progress |
| `epic:sentinel-agents` | in-progress |

## Work streams (milestone:work-streams)

Tune how work flows through the hub and out to the runners: trouble noticed elsewhere arrives as work, each runner takes
the kinds of work it is meant for, a change too large to share the road gets it to itself, and each kind of session runs
on the settings suited to it.

| Epic                         | Status  |
| ---------------------------- | ------- |
| `epic:signals`               | planned |
| `epic:tagging`               | planned |
| `epic:chokepoint/chokepoint` | planned |
| `epic:chokepoint/epic-dwf`   | planned |
| `epic:worker-profiles`       | planned |

## Foundational seams (milestone:foundational-seams)

Run blizzard on the tools they already use, not only the ones it was first built on: each seam the fleet was drawn along
— the coding harness first — opened from the one tool it shipped with to the range of tools its users actually work in.

| Epic                  | Status  |
| --------------------- | ------- |
| `epic:adapters/codex` | planned |

## Human in the loop (milestone:human-in-the-loop)

Stop being the wire between the fleet and everything it needs: it reaches them wherever they are when a decision is
genuinely theirs, settles CI's verdict itself when it is not, and takes a word of direction mid-flight without the
session being taken over.

| Epic               | Status  |
| ------------------ | ------- |
| `epic:chat`        | planned |
| `epic:ci-feedback` | planned |
| `epic:steering`    | planned |

## Mobile (milestone:mobile)

Carry the fleet in a pocket: watch the night, answer a question, and unblock a chunk from a phone, through notifications
that arrive the way the phone's own do.

| Epic           | Status  |
| -------------- | ------- |
| `epic:pwa`     | planned |
| `epic:android` | planned |
| `epic:ios`     | planned |

## Maintenance (milestone:maintenance)

**Evergreen.** Run a fleet that stays current and carries nothing nobody uses: the tools and versions it is built on are
kept up to date, and what is no longer useful is announced as going, then taken away.

| Epic                                    | Status  |
| --------------------------------------- | ------- |
| `epic:feature-removal/graph-retries`    | planned |
| `epic:feature-removal/default-delivery` | planned |
| `epic:feature-removal/opencode-1`       | planned |
| `epic:feature-removal/model-defaults`   | planned |
| `epic:feature-removal/python-clients`   | planned |
| `epic:version-upgrades`                 | planned |

## Future state

Ideas for where the fleet goes next, not yet needed by any milestone.

| Epic                                           | Status    |
| ---------------------------------------------- | --------- |
| `epic:config/model-resolution`                 | planned   |
| `epic:config/shared-settings`                  | planned   |
| `epic:preview`                                 | planned   |
| `epic:provider-kit`                            | planned   |
| `epic:terraform-provider`                      | planned   |
| `epic:untrusted-runners`                       | planned   |
| `epic:tenant-telemetry`                        | planned   |
| `epic:demo`                                    | planned   |
| `epic:code-harness-window/agent-observer`      | planned   |
| `epic:code-harness-window/swarm-view`          | planned   |
| `epic:lab/bench`                               | planned   |
| `epic:lab/experiment`                          | planned   |
| `epic:lab/lab-runner`                          | planned   |
| `epic:lab/specimen`                            | planned   |
| `epic:lab/verdict`                             | planned   |
| `epic:lab/lab-board`                           | planned   |
| `epic:lab/seeded-defects`                      | planned   |
| `epic:lab/evidence`                            | planned   |
| `epic:advanced-delivery/gitlab`                | planned   |
| `epic:advanced-delivery/trains`                | planned   |
| `epic:advanced-deployment`                     | planned   |
| `epic:retention`                               | planned   |
| `epic:ui-design-language`                      | delivered |
| `epic:ui-redesign`                             | planned   |
| `epic:resilience/provider-outages`             | planned   |
| `epic:documentation`                           | planned   |
| `epic:node-checks`                             | planned   |
| `epic:media`                                   | planned   |
| `epic:monorepo-foundation/moon-adoption`       | planned   |
| `epic:monorepo-foundation/flat-project-layout` | planned   |
| `epic:monorepo-foundation/affected-ci`         | planned   |
| `epic:monorepo-foundation/openapi-comparison`  | planned   |
