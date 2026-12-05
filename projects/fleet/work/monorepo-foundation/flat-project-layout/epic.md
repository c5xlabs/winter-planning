---
epic: monorepo-foundation/flat-project-layout
refinement: outline
status: planned
---

# Put Blizzard's projects in one flat directory

Part of `initiative:monorepo-foundation`.

## The problem

An engineer opening Blizzard's checkout can find the Python source and the Angular workspace, but that split gives the
new executables and standalone API specs no obvious home. Reorganizing the code while changing the build would make
packaging regressions harder to isolate.

## The outcome

In the Blizzard code repository, each app, shared library, and API spec has its own direct child directory under
`projects/`. The existing Python distribution moves to `projects/blizzard/` as one package. The Angular apps
`projects/hub-web/` and `projects/runner-web/` and their shared library `projects/fleet-web/` remain one Angular
workspace. The Rust CLIs land in `projects/hub-cli/` and `projects/runner-cli/`; the Go daemons land in
`projects/hub-daemon/` and `projects/runner-daemon/`.

The moved Python project still produces one wheel with both Angular apps embedded, and the hub container still builds
from that wheel. Workspace configuration, shared non-OpenAPI contracts, and tests that exercise multiple running
components can stay at the repository root.

## Depends on

`epic:monorepo-foundation/moon-adoption` establishes the build and test baseline to verify after moving the projects.
