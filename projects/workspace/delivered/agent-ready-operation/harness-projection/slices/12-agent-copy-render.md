---
name: agent-copy-render
external: github:paul-gross/winter#599
depends-on:
  - epic:agent-ready-operation/agent-model-resolution
  - harness-module
---

# Agent copy names, bytes, and installed-copy status

Builds what one agent copy is called and holds, and the comparison of a copy on disk with it: `suffix`, `file_name`, and
`serialize` of a `NativeAgent`, and `CopyStatus` with `OnDisk::status`, which agent drift and `winter agents` share.
Builds [agents.md](../spec/agents.md), Domain and Serializing, and [drift.md](../spec/drift.md), Domain (`copies.rs`)
and Installed copies. What a `NativeAgent` holds is
[native-fields.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/native-fields.md)'s. Delivers
the format, naming, identity, and body bullets of `product:agent-discovery` and the agent half of
`engineering:projection-equivalence`; the YAML writer is checked against the resolver of
`engineering:agent-ready-operation/agent-model-resolution/yaml-reading`, and the TOML document follows
`engineering:toml-library` and `decision:toml-parity`. Native override blocks pass through as written, with no harness
version check, under `decision:agent-ready-operation/harness-projection/harness-compatibility`.

## Change

- `harness/agents.rs` holds `suffix` (`.md`, `.toml`, `.md`), `file_name` (`<prefix>-<file_stem><suffix>`, from the
  resolved name), and `serialize`: for Claude and OpenCode, `---`, a block-style YAML mapping of the fields in order,
  `---`, then a blank line and the body when the body is not empty; for Codex, a TOML document of the fields in order,
  `developer_instructions` among them, written by the `toml` crate; UTF-8 bytes.
- The YAML writer quotes every string a YAML 1.1 reader would take for another type and writes non-ASCII text as itself;
  layout and quoting style are the emitter's.
- `harness/copies.rs` holds `CopyStatus` and `OnDisk` with `status`: the path under the harness agent directory named by
  `file_name`; not a file with links followed, or unreadable, `Missing`; bytes equal to `serialize` `InSync`; else
  `Stale`.
- `context/architecture/structure.md`'s `harness` row lists `agent_models` among what it may call; `agent_models` never
  calls `harness`. Its `toml` row, and the row of any crate the YAML writer uses, name `harness/agents.rs` among their
  users.
- `lib.rs` re-exports `CopyStatus` and `OnDisk`; nothing in the binary calls them yet.

## Acceptance

- Unit tests of `file_name`: an agent `rev` whose frontmatter `name` is `review`, under prefix `kit`, is
  `kit-review.md`, `kit-review.toml`, `kit-review.md` per harness.
- Unit tests of `serialize` over `NativeAgent`s built with `native`: the Claude and Codex copies carry `name: review`
  while the file is `kit-review.*`, and the OpenCode copy carries no `name` field and `mode: subagent`; the Claude and
  OpenCode copies end with the body after a blank line; an empty body ends at the closing `---`; the Codex copy holds
  the body as `developer_instructions` and no body after the document.
- A unit test: string values `yes`, `on`, `null`, `~`, `1.0`, `017`, `0x1f`, `2024-01-01`, `.inf`, `Grüße`, and a
  multi-line text, written as YAML and read back by the canonical-agent parser's YAML reader, give the same strings;
  integer, boolean, list, and nested mapping values of an override block give the same values, an integer beyond 64 bits
  such as `123456789012345678901234567890` in a `claude` block included, written exactly.
- A unit test: each Codex copy parses with the `toml` crate to the fields of its `NativeAgent`, in values.
- A unit test: an override block key no harness defines reaches the copy as written.
- Unit tests of `OnDisk::status` over a temporary tree: a copy written with `serialize` is `InSync`; one byte changed is
  `Stale`; a copy holding the same values in another YAML layout is `Stale`, as agents.md, Serializing, notes; an absent
  file, a directory, and an unreadable file are `Missing`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Writing copies and pruning: `agent-copy-writes`; the pass that renders and writes them: `agent-pass`.
- Which fields a copy holds, and the dropped tool restriction: `epic:agent-ready-operation/agent-model-resolution`.
