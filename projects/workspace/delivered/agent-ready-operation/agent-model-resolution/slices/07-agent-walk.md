---
name: agent-walk
external: github:paul-gross/winter#585
depends-on:
  - canonical-parse
  - epic:agent-ready-operation/extension-declarations
---

# Find and read the agents of each adopted extension

Adds the file side of `canonical.rs`: which files of an extension are agents, how one is read, and the one read-only
walk of known agents. Builds `KnownAgent`, `SourceError`, `AgentsDirType`, `Uncaught`, `agents_root`, `candidate_files`,
`read_agent`, and `known_agents` of [canonical-agent.md](../spec/canonical-agent.md), Domain, with its Agent files,
Reading, and Walking known agents sections, over the extensions and `adopts` of
[extension-set.md](../../extension-declarations/spec/extension-set.md) and the manifest of
[extension-manifest.md](../../extension-declarations/spec/extension-manifest.md). Delivers the agent-files bullet of
`product:canonical-agent-input` and the walk's half of its repeated-name bullets, under
`decision:agent-ready-operation/agent-model-resolution/canonical-compatibility` and `decision:reference-crashes`, whose
`NotUtf8` and `Uncaught` reports are registered deviations of
`decision:agent-ready-operation/agent-model-resolution/resolution-failures`.

## Change

- `agents_root` takes the manifest's `agents_dir` as declared, else `agents` then `.claude/agents`, and answers the
  first that is a directory under the extension's source, links followed; an `agents_dir` that is not a string is
  `AgentsDirType`.
- `candidate_files` lists the files of the root as Agent files gives them, sorted by name, without descending into a
  subdirectory; a directory that cannot be listed gives none. The stem passed to `parse` is the file name without its
  last extension, as Python's `Path.stem` gives it.
- `read_agent` decodes the bytes as UTF-8, replaces `\r\n` and each lone `\r` with `\n`, and calls `parse` with the
  stem; a read error is `SourceError::Read`, bytes that are not UTF-8 `NotUtf8`, and a parse failure `Parse`.
- `known_agents` walks the extensions in the order given as Walking known agents gives it: `adopts(mode, e, Agents)`,
  the manifest load, `agents_root`, then each candidate. `HooksNotTable` and `AgentsDirType` reach `on_uncaught` and
  skip the extension; another manifest failure skips it with no call; a file that fails reaches `on_unreadable` with the
  extension's name, the path, and the cause, and the walk goes on. Nothing dedupes names.
- `lib.rs` re-exports the new names on the `canonical` line. The `agent_models` row of
  `context/architecture/structure.md` gains `extensions` and the file port among what the module may call.

## Acceptance

- Unit tests of `agents_root` over `MemoryFiles`: with `agents/` and `.claude/agents/` both present it answers
  `agents/`; with only `.claude/agents/` that; with `agents_dir = "custom"` only `custom/`, the defaults unread; a link
  to a directory is followed; with none it answers `None`; `agents_dir = 3` is `AgentsDirType` with an integer found.
- A unit test of `candidate_files`: of `b.md`, `a.md`, `README.md`, `notes.txt`, `X.MD`, `sub/c.md`, and a link `l.md`
  to a file, it lists `a.md`, `b.md`, and `l.md` in that order.
- Unit tests of the stem: `app-runner.md` gives `app-runner`, `a.b.md` gives `a.b`, and `.md` gives `.md`; a file with
  no `name` is the agent its stem names.
- Unit tests of `read_agent`: a body written with `\r\n` and lone `\r` line ends reads with `\n`; bytes that are not
  UTF-8 are `NotUtf8`; a file without frontmatter is `Parse(NoFrontmatter)`.
- Unit tests of `known_agents`: under `none` it is empty; under `winter` an extension without a manifest contributes
  nothing and one with a manifest contributes its agents, as extension-set.md, Adoption, gives it; each `KnownAgent`
  carries the extension's name, the manifest's prefix, and the path.
- Unit tests of the failures: an extension whose manifest `hooks` is not a table calls `on_uncaught` with
  `HooksNotTable` naming it, and the next extension is still walked; an `agents_dir` that is not a string calls
  `on_uncaught` with `AgentsDir`; another manifest failure calls neither callback; an unparsable file and a file that is
  not UTF-8 each call `on_unreadable` with the extension, the path, and the cause, and the next file is still read.
- A unit test: two files naming the agent `alpha` in one extension, and a third `alpha` in a second extension, are three
  `KnownAgent`s in walk order.
- `cargo dev gate slice` exits 0.

## Out of scope

- How each reader reports `on_unreadable` and `on_uncaught`: `override-check`, `agents-command`, and
  `epic:agent-ready-operation/harness-projection`.
- The doctor warning of a name repeated across extensions: `epic:agent-ready-operation/workspace-diagnostics`.
