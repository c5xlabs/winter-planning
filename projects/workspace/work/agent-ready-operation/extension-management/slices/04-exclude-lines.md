---
name: exclude-lines
external: github:paul-gross/winter#574
depends-on:
  - space-dir
  - epic:agent-ready-operation/extension-declarations
---

# Compute an eligible repository's extra exclude lines

Adds `extensions::exclude_lines::extra`: the skill and agent globs of an adopted extension's prefix, then its declared
`[excludes]` paths and space-kind rules, applied whole or not at all. Builds
[exclude-lines.md](../spec/exclude-lines.md), Domain (`extra`) and Interfaces (`globs`, `extra`, `rule`, `escaped`), and
the exclude-lines row of [activation.md](../spec/activation.md), Non-failing RepoError events. Delivers
`engineering:exclude-authority` (root refusal, normalisation, escaping) and the first and third acceptance bullets of
`product:extension-assets`, and the "no guessed cleanup" half of `product:extension-reconciliation`' fifth bullet, over
the set, `adopts`, and manifest of `epic:agent-ready-operation/extension-declarations`.

## Change

- `crates/core/src/extensions/exclude_lines.rs` holds `extra(ports, workspace, homes, repository, emit)`:
  - `adopts(mode, r, ExcludeGlobs)` false, opted-out repositories included: `([], true)`, no event, no manifest read;
  - the manifest load failing with `ExcludesDeclaration`: a `RepoError`, repo the repository's name, and `([], false)`;
    failing otherwise: a `RepoError` and `([], true)`;
  - else `globs(prefix)`, the nine lines in the spec's order, then the `[excludes]` paths, then `rule(kind)` per space
    kind, skipping `None`, de-duplicated with the first kept.
- `rule(kind)` folds `.` and `..` of `space_dir(kind)` and of the root lexically, without resolving links; a kind equal
  to the root is a `RepoError` and `(globs(prefix), false)`, keeping no declared path or rule; one outside the root is
  `None` without a message; else `/` + each escaped component + `/`. `escaped` puts `\` before each of `\ * ? [ ]` and
  turns a trailing space into a backslash and the space.
- It writes nothing and creates no directory. No caller yet: `lib.rs` re-exports `extra` by name, under a name that does
  not clash, as exclude-lines.md, Domain, gives it, so the gate's denied dead-code warning does not fire before
  `exclude-lines-wiring` calls it.
- `context/architecture/structure.md` gains the `extensions/exclude_lines.rs` row.

## Acceptance

- Unit tests over the in-memory file port and a fixed `Homes`, one manifest per case:
  - an adopted extension with prefix `kit` and no `[excludes]` gives the nine globs in order and `true`;
  - `paths = ["/a/", "b"]` and a space kind under the root give the globs, `/a/`, `/b`, and the kind's rule, in that
    order; a path equal to the kind's rule appears once;
  - an opted-out standalone, and an adopted one under `none`, give `([], true)`, emit nothing, and read no manifest;
  - under `all`, a manifest-less standalone gives the globs of its catalog name;
  - a manifest whose `[excludes]` holds an unknown field gives one `RepoError` and `([], false)`;
  - a manifest that is not TOML gives one `RepoError` and `([], true)`;
  - with `[space] root = "."` and `paths = ["/a/"]`, a kind written `.` or `a/..` resolves to the root and gives one
    `RepoError` and the globs alone, without `/a/`, and `false`;
  - a space kind under `~/` with `own` outside the root gives no rule and no event;
  - kind directories named `a*b`, `[x]`, `c\d`, and `e` followed by a space give `/a\*b/`, `/\[x\]/`, `/c\\d/`, and
    `/e\ /`;
  - after every case the writer has recorded no write and no directory creation.
- `cargo dev gate slice` exits 0.

## Out of scope

- Calling `extra` from `ws init` and `ws prune`: `exclude-lines-wiring`.
- Validating `[excludes]` itself: `epic:agent-ready-operation/extension-declarations`.
