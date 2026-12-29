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

Blocked. On 1.18.25 and 1.19.6, neither the tool listing nor `debug agent` reports the session's MCP tools before the
first model request. Telemetry arrives after the step. Keep `sentinel_launch` absent until the harness can prove the
complete inventory before that request. See [runner.md](../spec/runner.md#held-to-two-tools).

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
