# Harness projection decisions

## Supported harness versions (decision:agent-ready-operation/harness-projection/harness-compatibility)

**Decider:** product owner

As in the reference tool, no harness version is checked or named as a baseline. Projection writes its fixed Claude Code,
Codex, and OpenCode layouts and passes each agent's native override block through as written, with no diagnosis of
fields a harness version may not support. Evidence against real harness versions belongs to
`epic:rust-adoption/parity-validation`, not to this epic's acceptance.

## Failures the reference does not catch (decision:agent-ready-operation/harness-projection/crash-reports)

**Decider:** product owner

Under `decision:reference-crashes`, where the reference tool ends a command with an unhandled error and a traceback, the
binary reports the failure and goes on: a workspace `SKILL.md` that is not UTF-8 is a workspace-skills repository error
in `ws init`, which skips the workspace-skills exclude block and fails the projects target while the run continues; in
`winter doctor`, a `skills_dir` that is not a string, a `SKILL.md` that is not UTF-8 read for the copy hash, a file or
directory of a skill tree the copy hash cannot list or read, and an agent source that is not UTF-8 are each a probe
error naming that source.
