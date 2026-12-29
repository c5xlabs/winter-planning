---
name: hold-opencode-one
external: github:c5xlabs/winter-fleet#3137
depends-on:
  - hold-a-session
code:
  - blizzard/src/winter_fleet/runner/harness/opencode/declaration.py::OpenCodeDeclaration
  - blizzard/src/winter_fleet/runner/harness/opencode/adapter.py::OpenCodeAdapter
---

# OpenCode 1 held to the tools

Gives OpenCode 1 a sentinel launch that reaches web lookup and the `winter` tool and nothing else. Delivers
`engineering:sentinel-tools` for this harness. Spec [runner.md](../spec/runner.md#held-to-two-tools). Nothing calls the
launch yet.

## Change

- Adds the launch with the spec's configuration, web search turned on, and a configuration home that holds only the
  operator's `provider` section. The prompt goes on standard input.
- The resolved tools and rules are read back before the session is trusted.
- A worker's launch is unchanged. `blizzard-mock`'s OpenCode honours the rules and the server.

## Acceptance

- An operator's rule or agent that allows `bash` does not reach the session, under every value of `autonomy`
  (`blizzard:component-test-scoped`).
- Against the mock, a shell, a file read, and an unknown tool are denied, and the `winter` tool works on the first
  message and after a resume (`blizzard:component-test-scoped`, `blizzard-mock:unit-test-scoped`).
- Against the live harness, neither a command nor a file read succeeds, and web search and web fetch both answer
  (`blizzard:manual-sentinel-lockdown`).
