---
name: sentinel-launch-seam
depends-on:
  - sentinel-tool-server
  - serve-sentinels
code:
  - blizzard/src/winter_fleet/runner/harness/declaration.py::IHarnessDeclaration
  - blizzard/src/winter_fleet/runner/process/child_env.py::AllowlistedEnv
  - blizzard/src/winter_fleet/runner/harness/process_launch.py::IProcessLauncher
---

# The seam a harness launches through

Adds what a harness must supply to run a sentinel, with every harness supplying nothing. Delivers
`engineering:empty-workdir`, `product:no-workspace` (`decision:sentinel-agents/no-workspace`), and the refusal
`product:sentinel-tools` rests on. Spec [runner.md](../spec/runner.md#the-session). Nothing launches a session yet.

## Change

- `IHarnessDeclaration` gains `sign_in_env` and `sentinel_launch`, which is `None` by default. A harness without a
  launch is not one a sentinel can be given.
- Adds the conversation's directory, empty and private, the session's environment from the spec's list, the runner's
  socket and its secret, and `confirm_lockdown`, which compares the tools a session reports with the three.
- `IProcessLauncher.launch` takes text for the child's standard input, which stays empty when none is given.
- `blizzard-context` gains the method `blizzard:manual-sentinel-lockdown`: a live session of one harness, under
  `dangerous` autonomy, is asked to run a command and to read a file, directly and through the Winter Fleet CLI, then to
  search and read the web. It is run again when an admitted harness version changes.

## Acceptance

- The directory is empty, mode 0700, and gone afterwards, and no environment is claimed
  (`blizzard:component-test-scoped`).
- A variable in `[worker]` `env`, `env_file`, or `env_passthrough` that is neither in `sign_in_env` nor `sentinel_env`
  is absent, and so is any hub token (`blizzard:unit-test-scoped`).
- `confirm_lockdown` refuses one tool too many, one too few, and no report at all (`blizzard:unit-test-scoped`).
- Text given to a launch reaches the child's standard input whole, and a worker's launch still gives none
  (`blizzard:component-test-scoped`).
- No bound harness has a sentinel launch (`blizzard:unit-test-scoped`).
- The new method is declared and its links resolve (`blizzard-context:markdown-lint`, `blizzard-context:reference-lint`,
  `blizzard-context:registry-drift`).
