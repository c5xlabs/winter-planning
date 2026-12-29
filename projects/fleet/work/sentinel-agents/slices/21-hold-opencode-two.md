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

Gives OpenCode 2.4.4 and later a sentinel launch that reaches web lookup and the `winter` tool and nothing else.
Delivers `engineering:sentinel-tools` for this harness. Spec [runner.md](../spec/runner.md#held-to-two-tools). Nothing
calls the launch yet.

## Change

- Adds the launch: the server and the search provider from the conversation's private configuration, code mode off, and
  a drive request whose rules deny everything but the three tools. Every ask is rejected.
- Before each first or resumed prompt, intercept the generation probe in the runner plugin, read the session's rules
  from the service and verify the session ID and exact inventory. Check the context on each real turn.
- A worker's drive is unchanged. `blizzard-mock`'s OpenCode 2 honours the rules and the server.

## Acceptance

- Earlier versions cannot serve a sentinel. A missing, empty, late or wrong-session probe, any other inventory or
  unexpected rules prevent the prompt. A changed context stops the session (`blizzard:component-test-scoped`).
- Another session on the same service keeps its own rules, and cannot reach this one's server
  (`blizzard:service-test-scoped`).
- Against the mock, a shell, a file read, a subagent, and an unknown tool are denied, and the `winter` tool works on the
  first message and after a resume (`blizzard:component-test-scoped`, `blizzard-mock:unit-test-scoped`).
- Against the live harness, neither a command nor a file read succeeds, and web search and web fetch both answer
  (`blizzard:manual-sentinel-lockdown`).
