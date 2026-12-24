---
name: sentinel-tool-server
depends-on:
  - sentinel-cli-mode
code:
  - blizzard/src/winter_fleet/runner/cli/__init__.py::services
---

# The one tool that runs the CLI

Adds the stdio server through which a session runs `winter hub`. Delivers `decision:sentinel-agents/tool-channel` for
`engineering:sentinel-tools`. Spec [runner.md](../spec/runner.md#held-to-two-tools). Nothing launches it yet.

## Change

- `winter-fleet runner sentinel-tool` serves one tool, `winter`, over stdio, on the `mcp` package, added as a dependency
  if no other change has.
- Finds the installed native hub client as the spec says, and answers none for one older than the runner's release.
- Each call asks the runner's socket for the wake in hand, then runs that client with the arguments as given, no shell,
  a cleared environment, and a new call id.
- It answers with the exit code, the output up to 64 KiB, and the call id, within 120 seconds.

## Acceptance

- Arguments holding `;`, `$(…)`, quotes, and newlines reach the CLI unchanged (`blizzard:component-test-scoped`).
- A call made before `started` is acknowledged waits for it; one made after the wake closes, or with a wrong secret, is
  refused (`blizzard:component-test-scoped`).
- The child's environment holds the spec's names and no other (`blizzard:component-test-scoped`).
- With no launcher, no installed client, or an older one, no client is found and the reason names which
  (`blizzard:component-test-scoped`).
- A `.winterrc` changed after the client was found does not change what runs (`blizzard:component-test-scoped`).
- Output past the limit is cut and says so, and a command past the time limit is stopped with its children
  (`blizzard:component-test-scoped`).
