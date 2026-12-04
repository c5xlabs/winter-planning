# Agent model resolution decisions

## Canonical compatibility (decision:agent-ready-operation/agent-model-resolution/canonical-compatibility)

**Decider:** product owner

Agent files are read as the reference tool reads them. A file must open with a closed YAML frontmatter block that is a
mapping and give a non-empty string `description`, or the agent is skipped with a warning; it is also skipped when
`name` is a non-empty value that is not a string (an empty one, such as `""`, `0`, or `false`, falls back to the stem),
`model` is an empty string or not a string, `tools` is neither `"*"` nor a list of strings (so Claude Code's
comma-separated `tools: Read, Grep` is refused), or a `claude`, `codex`, or `opencode` block is not a mapping; an
omitted `name` is the file's stem, and every installed file is named `<prefix>-<name>` from that name, not from the
stem; an omitted or null `model` is the `sonnet` tier, and `tools` is optional. Unknown top-level fields are ignored
without a message. Agents of the same name in different extensions are both installed under their prefixes, and only
`winter doctor` warns.

## Native permission policy (decision:agent-ready-operation/agent-model-resolution/permission-policy)

**Decider:** product owner

As in the reference tool, the canonical `tools` list is dropped for Codex and OpenCode with a warning, the agent is
always installed, and the warning is left out when the agent sets that harness's native access key (`sandbox_mode` for
Codex, `permission` for OpenCode), which is read as the author's own access decision for it. Nothing checks that the
native setting is as narrow as the tool list.

## Bundled model defaults (decision:agent-ready-operation/agent-model-resolution/default-catalog)

**Decider:** product owner

The built-in tier table ships in the binary and changes only with a release, as in the reference tool; a workspace's
`[model_tiers]` remaps any cell, and an upgrade can change the model of an agent whose cell is not remapped. Its cells
are the reference tool's, except that two stale OpenCode cells are refreshed, which is a registered deviation:

| Tier     | Claude   | Codex           | OpenCode                                                               |
| -------- | -------- | --------------- | ---------------------------------------------------------------------- |
| `fable`  | `fable`  | `gpt-6-astra`   | `anthropic/claude-fable-5-2` (reference: `anthropic/claude-fable-5-1`) |
| `opus`   | `opus`   | `gpt-6.1-sol`   | `anthropic/claude-opus-5-5`                                            |
| `sonnet` | `sonnet` | `gpt-6.1-terra` | `anthropic/claude-sonnet-5-5`                                          |
| `haiku`  | `haiku`  | `gpt-6-luna`    | `anthropic/claude-haiku-5-5` (reference: `anthropic/claude-haiku-4-5`) |

This epic's [tier table](./spec/tier-table.md) carries the built-in cells; the delivered
[configuration model](../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md)'s
table holds the reference values and stays frozen. The two refreshed identifiers are confirmed against `opencode models`
before the binary ships them.

## Invalid resolution behavior (decision:agent-ready-operation/agent-model-resolution/resolution-failures)

**Decider:** product owner

Failures fall where the reference tool puts them. A malformed shape inside `[model_tiers]` or `[agent_model_overrides]`
(an unknown harness or key, an empty value) and a bare override string naming an unknown tier are configuration load
errors, and every command exits 1. A `[model_tiers]` that is not a table is ignored without a message. An unknown tier
in an agent's own `model`, a tier without a mapping for a harness, and a bare override string whose tier has no mapping
for a harness are failures of that agent alone: `ws init` warns and skips the agent on every harness, with
`decision:agent-ready-operation/last-good-policy` pruning its earlier copies, and `winter agents` reports the error in
that agent's cells, keeps every other cell, and exits 0. An override naming no known agent is a warning in `ws init` and
listed by `winter agents`. A tier is consulted only when no agent override and no per-harness model in the agent
applies, so either rescues a broken tier for its harness. A `codex` block value that TOML cannot hold, a null at any
depth or a key that is not a string, is a per-agent failure too: `ws init` warns, skips the agent, and prunes its
copies, `winter agents` reports that cell's error and exits 0, and the doctor agent probe reports a finding for that
agent. This is a registered deviation: the reference tool fails unhandled, ending that extension's agent pass and its
prune in `ws init` and the whole of `winter agents` and the doctor probe. A canonical agent file that is not UTF-8 is
read as an unreadable file is: `winter agents` and the override check each log a warning naming it and skip it, and
harness-projection's agent pass reports it for its extension; the reference tool ends `winter agents` and `ws init`
unhandled, so this is a registered deviation under `decision:reference-crashes`.

## Recursive frontmatter values (decision:agent-ready-operation/agent-model-resolution/recursive-values)

**Decider:** product owner

An alias inside the node its anchor names, as in `a: &x [1, *x]`, makes a value that contains itself. The reference's
`safe_load` builds it and its Claude and OpenCode copies write it back with anchors. The binary refuses it as a `Yaml`
parse error, so the agent is reported and skipped as any malformed frontmatter is. A registered deviation under
`decision:visible-gap-policy`: no agent definition needs a recursive value, and holding one would make every reader and
writer of frontmatter values handle cycles.
