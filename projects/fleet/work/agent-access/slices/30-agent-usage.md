---
name: agent-usage
external: github:c5xlabs/winter-fleet#3165
depends-on:
  - run-as-cli
  - held-chunks
  - events-by-actor
---

# Teach agents to use their access

Tells an agent in a marked step what it holds and how to act with it, and tells an assistant at a person's side how to
queue such work. Covers `decision:agent-access/agent-surface` in `blizzard-usage` and the context the CLI ships. Spec
[Environment of a session](../spec.md#environment-of-a-session) and
[Choosing and showing](../spec.md#choosing-and-showing).

## Change

- `context/workers.md` says a step has hub access only when its graph marks it, that `winter hub` then works with no
  sign-in, that a refusal names the verb, and that an agent reports it rather than looking for another credential.
- `context/connection.md` says a fleet session's commands never use the machine's sign-in.
- `context/work/prepare.md` covers `--run-as`, `context/work/control.md` and `context/work/respond.md` the
  `outranked-by-work` refusal, and the events filter.
- The topics the CLI ships, in `blizzard/projects/fleet-cli-core/context/topics/`, say the same.

## Acceptance

- The shipped topics load and every command they show exists (`fleet-cli:slice`).
- In `blizzard-usage`, `dprint check` and `rumdl check .`, the checks its `CONTRIBUTING.md` names, pass, and reading
  each link and command against the native client's contract finds none that is missing. That repository declares no
  method ids.
