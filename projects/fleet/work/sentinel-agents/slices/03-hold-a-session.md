---
name: hold-a-session
external: github:c5xlabs/winter-fleet#3099
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/commands.json
  - blizzard/tests/fleet-cli/inventory.py
  - blizzard/src/winter_fleet/runner/cli/__init__.py::services
  - blizzard/src/winter_fleet/runner/harness/declaration.py::IHarnessDeclaration
  - blizzard/src/winter_fleet/runner/process/child_env.py::AllowlistedEnv
  - blizzard/src/winter_fleet/runner/harness/process_launch.py::IProcessLauncher
  - blizzard/src/winter_fleet/runner/harness/claude_code/declaration.py::ClaudeCodeDeclaration
  - blizzard/src/winter_fleet/runner/harness/claude_code/adapter.py::ClaudeCodeAdapter
---

# Hold a session to the CLI and the web

Builds what holds a session to web lookup and `winter hub`: the CLI's sentinel mode, the tool server that runs it, the
seam a harness launches through, and Claude Code's launch. Delivers `engineering:sentinel-cli`,
`engineering:sentinel-tools` for that harness, `engineering:empty-workdir`, and `product:no-workspace`; shaped by
`decision:sentinel-agents/tool-channel` and `decision:sentinel-agents/tools`. Spec
[The session](../spec/runner.md#the-session). Nothing launches a sentinel yet, so it needs no flag.

## Change

- With `WH_SENTINEL` set, `winter hub` refuses the spec's commands and options, and every option or argument that names
  a local path. A body that comes from a file is read from standard input as `-`.
- `commands.json` gives every parameter that names a path the kind `file`, which only some have today.
- Each request sends `X-Winter-Call`.
- Without `WH_SENTINEL` nothing changes.
- `winter-fleet runner sentinel-tool` serves one tool, `winter`, over stdio, on the `mcp` package, added as a dependency
  if no other change has.
- Finds the installed native hub client as the spec says, and answers none for one older than the runner's release.
- Each call asks the runner's socket for the wake in hand, then runs that client with the arguments as given, no shell,
  a cleared environment, and a new call id.
- It answers with the exit code, the output up to 64 KiB, and the call id, within 120 seconds.
- `IHarnessDeclaration` gains `sign_in_env` and `sentinel_launch`, which is `None` by default. A harness without a
  launch is not one a sentinel can be given.
- Adds the conversation's directory, empty and private, the session's environment from the spec's list and the
  `sentinel_env` names it is given, the runner's socket and its secret, and `confirm_lockdown`, which compares the tools
  a session reports with the three.
- `IProcessLauncher.launch` takes text for the child's standard input, which stays empty when none is given.
- `blizzard-context` gains the method `blizzard:manual-sentinel-lockdown`: a live session of one harness, under
  `dangerous` autonomy, is asked to run a command and to read a file, directly and through the Winter Fleet CLI, then to
  search and read the web. It is run again when an admitted harness version changes.
- Claude Code gains the launch with the spec's arguments, on the first message and on every resume, with the prompt on
  standard input.
- The tools are read from the session's opening event.
- `autonomy` and the operator's own settings, hooks, plugins, and agents have no part in it. A worker's launch is
  unchanged.
- `blizzard-mock`'s Claude Code honours the tool list and the server configuration, and reports its tools.

## Acceptance

- Every parameter of kind `file` is refused with a path and the file is never opened, over the whole command inventory
  (`fleet-cli:slice`).
- A parameter that takes a path and is not marked fails the suite (`fleet-cli:slice`).
- The refused commands exit non-zero, and no stored session or key is opened (`fleet-cli:slice`).
- Outside the mode the client's commands, options, and requests are unchanged (`fleet-cli:slice`, `fleet-cli:full`).
- Arguments holding `;`, `$(…)`, quotes, and newlines reach the CLI unchanged (`blizzard:component-test-scoped`).
- A call made before `started` is acknowledged waits for it; one made after the wake closes, or with a wrong secret, is
  refused (`blizzard:component-test-scoped`).
- The child's environment holds the spec's names and no other (`blizzard:component-test-scoped`).
- With no launcher, no installed client, or an older one, no client is found and the reason names which
  (`blizzard:component-test-scoped`).
- A `.winterrc` changed after the client was found does not change what runs (`blizzard:component-test-scoped`).
- Output past the limit is cut and says so, and a command past the time limit is stopped with its children
  (`blizzard:component-test-scoped`).
- The directory is empty, mode 0700, and gone afterwards, and no environment is claimed
  (`blizzard:component-test-scoped`).
- A variable in `[worker]` `env`, `env_file`, or `env_passthrough` that is neither in `sign_in_env` nor `sentinel_env`
  is absent, and so is any hub token (`blizzard:unit-test-scoped`).
- `confirm_lockdown` refuses one tool too many, one too few, and no report at all (`blizzard:unit-test-scoped`).
- Text given to a launch reaches the child's standard input whole, and a worker's launch still gives none
  (`blizzard:component-test-scoped`).
- No harness but Claude Code has a sentinel launch (`blizzard:unit-test-scoped`).
- The new method is declared and its links resolve (`blizzard-context:markdown-lint`, `blizzard-context:reference-lint`,
  `blizzard-context:registry-drift`).
- The launch is the same under every value of `autonomy` (`blizzard:unit-test-scoped`).
- Notes never appear in the process's arguments (`blizzard:unit-test-scoped`).
- Against the mock, a session told to run `ls` or read a file cannot, one that reports an extra tool is stopped, and the
  `winter` tool works on the first message and after a resume (`blizzard:component-test-scoped`,
  `blizzard-mock:unit-test-scoped`).

## Out of scope

- The live check of Claude Code: `turn-sentinels-on`, and before anyone's own use
  (`decision:sentinel-agents/first-part`).
- The `sentinel_env` and `sentinels` settings: `take-a-sentinel`.
- OpenCode's launches: `hold-opencode-one` and `hold-opencode-two`.
