---
name: skill-copy-content
external: github:paul-gross/winter#591
depends-on:
  - harness-module
---

# The OpenCode skill transform and the tree hash

Builds what a copied skill holds and how two trees are compared: `transform(name)`, which gives a copy's `SKILL.md` the
installed name, and `hash(tree, name?)`, which the copy install and drift inspection both compare with. Builds
[skills.md](../spec/skills.md), OpenCode transform and the tree hash. Delivers the OpenCode frontmatter bullet of
`product:skill-discovery` and the shared expected-content part of `engineering:projection-equivalence`.

## Change

- `harness/skill_copy.rs` holds `transform` as skills.md gives it: the text read with universal newlines; a missing
  leading `---` given a frontmatter holding `name: <name>`; an unclosed frontmatter left unchanged; the first `name:`
  line replaced, indentation dropped; otherwise `name: <name>` inserted as line 2.
- It holds `hash`: SHA-256 over every file of the tree with links followed, sorted by `/`-separated relative path, each
  file contributing its path, a NUL, its byte length in ASCII decimal, a NUL, and its bytes; with a name, the top-level
  `SKILL.md` contributes `transform(name)` of its text; an entry that is neither file nor directory after links are
  followed is skipped in either tree. It fails naming the path in the two ways skills.md, OpenCode transform and the
  tree hash, gives and [drift.md](../spec/drift.md), One entry, tells apart: a `SKILL.md` it transforms that is not
  UTF-8, and a file or directory it cannot list or read.
- Both read through `ReadFiles` alone; nothing calls them yet. `context/architecture/structure.md`'s `sha2` row names
  `harness/skill_copy.rs` among its users.

## Acceptance

- Unit tests of `transform` with name `kit-a`, one per row: no frontmatter; no closing line; a `name: a` line, also
  indented; a frontmatter without `name`; a CRLF input whose transformed text has LF line ends.
- Unit tests of `hash`: two trees with the same files in a different creation order hash equal; a changed byte, a
  renamed file, or an added empty file changes it; a link to a file hashes as that file; a dangling link and a FIFO are
  skipped.
- A unit test: `hash(source, Some("kit-a"))` equals `hash(copy, None)` when the copy's `SKILL.md` holds
  `transform("kit-a")` of the source's, and differs when the copy holds the source's `SKILL.md` unchanged.
- Unit tests of the failures: `hash(source, Some("kit-a"))` of a source whose `SKILL.md` is not UTF-8 fails as not UTF-8
  naming that file; a file that cannot be read, and a directory of the tree that cannot be listed, fail as unreadable
  naming it; `hash(copy, None)` of a copy whose `SKILL.md` is not UTF-8 hashes its bytes.
- A unit test: a source whose `SKILL.md` already holds `name: kit-a` with CRLF line ends, copied unchanged because the
  transform leaves its text as it is, never hashes equal to its source with name `kit-a`, as skills.md notes.
- `cargo dev gate slice` exits 0.

## Out of scope

- Writing the copy and applying the transform to it: `skill-copy-install`.
- Hashing in drift inspection, and the `DriftError` each failure becomes there: `skill-drift`.
