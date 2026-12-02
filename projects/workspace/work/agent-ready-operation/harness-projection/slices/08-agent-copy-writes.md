---
name: agent-copy-writes
external: github:paul-gross/winter#595
depends-on:
  - harness-module
  - file-port-writes
---

# Writing and pruning agent copies, and agent retraction

Builds the writes of an agent copy and the prune of an agent directory, which need no rendered agent: `write`, `prune`,
and `retract_agents`. Builds [agents.md](../spec/agents.md), One write and Prune and retraction, with the agent copy row
of [writes.md](../spec/writes.md), Interfaces. Delivers the agent-directory bullets of `product:projection-ownership`,
the legacy-link bullet included, and part of `engineering:projection-authority`, under
`decision:agent-ready-operation/artifact-ownership` and `decision:agent-ready-operation/write-recovery`.

## Change

- `harness/agents.rs` holds `write` as agents.md, One write, gives it: a symbolic link, dangling included, replaced by
  the file through `replace` without being followed, `AgentUpdated`; a file with equal bytes left alone; a file with
  other bytes through `update`, `AgentUpdated`; a file that cannot be read but can be opened for writing through
  `replace` with its `writable_mode`, `AgentUpdated`; nothing there through `update`, `AgentCreated`; a directory, or a
  file that cannot be opened for writing, the `io::Error`.
- It holds `prune`: no directory, nothing; a directory that cannot be listed, the `io::Error`; otherwise each entry,
  sorted by name, whose name starts `<p>-`, is not in `live`, and is a file with links followed or a symbolic link,
  dangling included, removed through `remove`, `AgentRemoved`. A directory is never removed.
- It holds `retract_agents(owner, p)`: `prune` with nothing live on each harness's agent directory in order, each
  removal `AgentRemoved` with repo `owner`; `Failed` with no event when a directory cannot be listed; `Stopped` with no
  event, the later harnesses left as they are, when an entry cannot be removed; else `Done`.
- Nothing calls them yet.

## Acceptance

- Unit tests of `write` over `OsFiles` in a temporary tree, one per row: a link to a canonical agent file outside the
  agent directory is replaced by a regular file and the canonical file's bytes and modification time are unchanged; a
  dangling link is replaced; equal bytes leave the modification time unchanged and emit nothing; other bytes are
  replaced and the file keeps its mode; a file of mode 0200 is replaced and keeps mode 0200; an absent file is created,
  `AgentCreated`; a directory at the path is an error and stays.
- Unit tests of `prune` with prefix `kit` and `live` holding `kit-a.md`: `kit-a.md` stays; `kit-b.md`, a dangling link
  `kit-c.md`, and a link `kit-d.md` to a file outside are removed, the outside file surviving; a directory `kit-e`,
  `kit.md`, and `other-a.md` stay; an absent directory is no error.
- A unit test: an agent directory that is itself a link to a directory is followed.
- Unit tests of `retract_agents("kit", "kit")`: copies in all three directories are removed, one `AgentRemoved` each
  with repo `kit`, `Done`; with a `WriteFiles` double whose removal fails in `.codex/agents`, `Stopped`, no event for
  it, and `.opencode/agent` unchanged; with `.claude/agents` not listable, `Failed`.
- A unit test of two threads writing different bytes to one copy in a loop while a third reads it: every read is one of
  the two contents whole.
- `cargo dev gate slice` exits 0.

## Out of scope

- The names and bytes of a copy: `agent-copy-render`.
- The agent pass and its wiring: `agent-pass`; retraction in `ws init`: `projection-steps`.
