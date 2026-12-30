---
name: operator-docs
external: github:c5xlabs/winter-fleet#3171
depends-on:
  - run-as-cli
  - run-as-board
  - held-bulk-changes
  - actor-picker
  - runner-trust-notice
  - token-renewal
---

# Document agents that act on the hub

Adds the operator's page on agent-operators, and the changes the epic makes to existing pages. It is written to the
surfaces as they landed, and says the capability is not yet on. Covers `product:run-as-chosen`,
`product:runners-trusted`, and `product:edits-held-to-reach` for readers. Spec [Interfaces](../spec.md#interfaces).

## Change

- A new page under `docs/deployment/` covers what each choice gives, whose grants bound it, who may change such work,
  and how to read what agents did.
- It states the accepted risks plainly: every runner is trusted (`decision:agent-access/runners-trusted`), and whoever
  can edit an issue can change what the agent is told (`decision:agent-access/changed-instructions`).
- `graph-node-keys.md` gains `acts_on_hub`; `cadences.md` and `config-documents.md` gain `run_as`; `worker-spawn.md` the
  session's environment; `runner-auth.md` and `remote-runner.md` the trust an added machine is given; `tracing.md` and
  `observability.md` the agent's spans and the events filter.
- `opencode-compatibility.md` says what a subagent on OpenCode 2 is given and when, and tells operators to keep no
  personal sign-in or installed key on a machine that runs it (`decision:agent-access/subagent-window`), and
  `chunk-operations/takeover.md` that a person who takes a session over acts with their own sign-in.
- `human-auth.md` says that a command in a fleet session never uses the machine's sign-in.

## Acceptance

- The pages' links, commands, and settings resolve against the code (`blizzard:docs-references`).
