---
epic: release-automation
refinement: final
status: in-progress
external: github:c5xlabs/winter#35
---

# Winter release automation

Provides shared release enablement for Platform, Workspace, and Fleet under `decision:shared-release-capability`; its
product requirements live in [requirements.md](./requirements.md).

## The problem

A working development build is not yet a repeatably distributed product. Across Platform, Workspace, and Fleet,
maintainers need a common way to identify, verify, and publish releases without inventing separate policies and release
machinery for every executable. A person running `winter install` needs every product's releases to arrive in the same
shape, or fetching one product's release teaches the installer nothing about the next.

Release readiness must not become a prerequisite for rapid foundation and launcher development. Packaging, signing,
publication credentials, and release-policy choices have their own delivery boundary
(`decision:release-delivery-separation`).

## The outcome

Maintainers adopt one governed release lifecycle for the suite's command-line products: a candidate published first and
promoted to stable from that source, notes written beside each change and gathered at the cut with upgrade notes first,
and published assets a stranger can trace to the workflow and commit that built them. Every release publishes its
archives in one agreed layout, so `winter install` fetches a Workspace, hub, or runner release exactly as it fetches any
other. Each product runs that lifecycle as checks in its own repository, against a policy and layout written once,
rather than as prose alone.

The platform executable is the first consumer. Its first release, `0.1.0`, reaches GitHub Releases through a candidate,
as verified archives for macOS and Linux that exclude the development sample, with a Homebrew formula proven in a
throwaway tap and ready for `epic:homebrew-tap` to publish. It goes first without forcing any other product to release
alongside it.

Consumer release work declares a dependency on `epic:platform/release-automation` through its epic's `## Depends on` or
release milestone's chart. Feature-development work does not acquire that dependency merely because its project will
eventually release through the shared capability.

## Left for later

- Fetching published component releases onto a person's machine: `epic:component-install`.
- Publishing the platform's formula to the live `c5xlabs/tap`: `epic:homebrew-tap`.

## What this epic is not

- A prerequisite for completing the foundation or implementing the launcher shim.
- Release tooling for services, container images, or web apps. The release policy applies to them, but their packaging
  integration waits until a product ships one.
- Workspace or Fleet feature implementation, product dispatch, or self-update.
- Enforcing a release train or published-release compatibility promises on unreleased development builds.
- Migrating every existing Blizzard release workflow or imposing its full cadence and support windows on the suite.

## Depends on

- `epic:cli-foundation` for the executable and its normal production build and verification commands.
