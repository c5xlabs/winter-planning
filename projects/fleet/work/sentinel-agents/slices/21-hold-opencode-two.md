---
name: hold-opencode-two
external: github:c5xlabs/winter-fleet#3137
depends-on:
  - hold-a-session
code:
  - blizzard/src/winter_fleet/runner/harness/opencode_v2/declaration.py::OpenCodeTwoDeclaration
  - blizzard/src/winter_fleet/runner/harness/opencode_v2/request.py::DriveRequest
---

# OpenCode 2 held to the tools

Gives OpenCode 2 a sentinel launch that reaches web lookup and the `winter` tool and nothing else. Delivers
`engineering:sentinel-tools` for this harness. Spec [runner.md](../spec/runner.md#held-to-two-tools). Nothing calls the
launch yet.

## Change

- Adds the launch: the server and the search provider from a configuration beside the conversation's directory, code
  mode off, and a drive request whose rules deny everything but the three tools. Every ask is rejected.
- The session's tools and rules are read back from the service before the session is trusted.
- A worker's drive is unchanged. `blizzard-mock`'s OpenCode 2 honours the rules and the server.

## Acceptance

- Another session on the same service keeps its own rules, and cannot reach this one's server
  (`blizzard:service-test-scoped`).
- Against the mock, a shell, a file read, a subagent, and an unknown tool are denied, and the `winter` tool works on the
  first message and after a resume (`blizzard:component-test-scoped`, `blizzard-mock:unit-test-scoped`).
- Against the live harness, neither a command nor a file read succeeds, and web search and web fetch both answer
  (`blizzard:manual-sentinel-lockdown`).
