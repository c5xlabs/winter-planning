---
epic: feature-removal/opencode-1
refinement: outline
status: planned
---

# OpenCode 1 support ends

Part of `initiative:feature-removal`; its requirements are inline below.

## The problem

OpenCode 2 was a rewrite, so the fleet drives each major version in its own way. Whoever changes how a runner works with
OpenCode has to build and prove it twice, and an operator reading the OpenCode guide has to work out which half is about
the version they run. `epic:adapters/opencode-2` kept both versions as equals because the fleet still ran OpenCode 1.
Its runners have since moved to OpenCode 2, and the older half is upkeep for a version it no longer uses.

## The outcome

Runners work with OpenCode 2 and later releases the fleet admits. An operator still on OpenCode 1 is told before support
ends, and after that is told plainly what to upgrade.

## What this epic is not

- A change to how graphs or runner settings name OpenCode. They say `opencode` before and after.
- A way to carry OpenCode 1 conversations into OpenCode 2. Open ones start afresh, as they do today when a runner moves.

## Requirements

### Warning before support ends (product:opencode-1-deprecated)

An operator whose runner uses OpenCode 1 learns, at least one release ahead, that it is going and what to do.

Acceptance:

- A runner on OpenCode 1 keeps taking work, and shows a warning that names its version and says to move to OpenCode 2.
- A runner on OpenCode 2 shows no warning.
- The upgrade notes give the steps for moving a runner to OpenCode 2.

### OpenCode 1 is refused (product:opencode-1-removed)

Once support ends, a runner that finds OpenCode 1 says so rather than failing partway through a step.

Acceptance:

- The runner offers no OpenCode work, and shows that its OpenCode version is too old and which version it needs.
- Other harnesses on the same host keep working.
- Transcripts, costs, and history of work done on OpenCode 1 can still be read on the hub.
- The OpenCode guide and compatibility check cover only the versions still supported.
