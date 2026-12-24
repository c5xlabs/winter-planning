---
name: hold-claude-code
depends-on:
  - sentinel-launch-seam
code:
  - blizzard/src/winter_fleet/runner/harness/claude_code/declaration.py::ClaudeCodeDeclaration
  - blizzard/src/winter_fleet/runner/harness/claude_code/adapter.py::ClaudeCodeAdapter
---

# Claude Code held to the tools

Gives Claude Code a sentinel launch that reaches web lookup and the `winter` tool and nothing else. Delivers
`engineering:sentinel-tools` for this harness; shaped by `decision:sentinel-agents/tools`. Spec
[runner.md](../spec/runner.md#held-to-two-tools). Nothing calls the launch yet.

## Change

- Adds the launch with the spec's arguments, on the first message and on every resume, with the prompt on standard
  input.
- The tools are read from the session's opening event.
- `autonomy` and the operator's own settings, hooks, plugins, and agents have no part in it. A worker's launch is
  unchanged.
- `blizzard-mock`'s Claude Code honours the tool list and the server configuration, and reports its tools.

## Acceptance

- The launch is the same under every value of `autonomy` (`blizzard:unit-test-scoped`).
- Notes never appear in the process's arguments (`blizzard:unit-test-scoped`).
- Against the mock, a session told to run `ls` or read a file cannot, one that reports an extra tool is stopped, and the
  `winter` tool works on the first message and after a resume (`blizzard:component-test-scoped`,
  `blizzard-mock:unit-test-scoped`).
- Against the live harness, neither a command nor a file read succeeds, and web search and web fetch both answer
  (`blizzard:manual-sentinel-lockdown`).
