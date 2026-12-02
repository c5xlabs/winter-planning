---
name: extension-set
external: github:paul-gross/winter#564
depends-on:
  - epic:parallel-workspaces/workspace-configuration
  - epic:parallel-workspaces/workspace-bootstrap
---

# Resolve which declared repositories act as extensions

Adds `crates/core/src/extensions.rs` with the extension set every consumer reads: `ExtensionKind`, `Membership`,
`Extension`, `ExtensionSet`, `resolve`, and `refresh_manifest`. Builds the Domain of
[extension-set.md](../spec/extension-set.md), apart from `Contribution` and `adopts`, and its Membership section.
Delivers the set side of `product:extension-inventory` (both kinds in one set, a project's source is its source
checkout, a double declaration is one extension) and of `product:extension-activation` (opted out, context only,
nested), and the provenance fields of `engineering:contribution-provenance`: kind, owner, source, configured overrides,
and membership. Under `engineering:domain-io-boundaries`, resolving reads the configuration, one file test per
repository, and the links on each `config_dir`, and writes nothing. It is the seam the rest of the epic and its consumer
epics stand on.

## Change

- `crates/core/src/extensions.rs` holds `ExtensionKind`, `Membership`, `Extension`, and `ExtensionSet` with the fields
  extension-set.md, Domain, gives them.
- `resolve(files, workspace)` builds the three lists by extension-set.md, Membership:
  - a standalone entry: source `standalone_location(root, name, path)`; `config_dir` the resolved `<root>/<config_dir>`;
    `prefix` the entry's, as written; `load` and `entry` the standalone entry's, else those of the project entry of the
    same name; in `extensions` when neither entry sets `extension = false`, else in `opted_out`, whatever the mode and
    whatever is on disk.
  - a project entry with no standalone of its name: source `<root>/projects/<name>`; `config_dir` the resolved
    `<root>/.winter/config/<name>`; `prefix` `None`; in `opted_out` when it sets `extension = false`, a nested project
    included; else in `extensions` when `<source>/winter-ext.toml` is a file; else in no list when `load` is `none` or
    neither `load` nor `entry` is set; else in `context_only`.
  - `manifest` on every member is whether `<source>/winter-ext.toml` is a file. `extensions` holds the standalones in
    merged order, then the project extensions in merged order; `opted_out` holds the standalones, then the projects.
- `resolve` takes `&dyn ReadFiles` and the `Workspace` alone: one `is_file` per declared repository name, the link reads
  of `ReadFiles::resolve` for each `config_dir`, no `read`, no write, no program, no git, and nothing kept between
  calls.
- `refresh_manifest(files, extension)` sets `manifest` again from one `is_file` of `<source>/winter-ext.toml`.
- `lib.rs` declares `extensions` and re-exports the four types, `resolve`, under a name that does not clash with
  `pins::resolve`, and `refresh_manifest` by name, for the component tests, as changes.md, A domain module, requires.
  `extensions.rs` declares `manifest`, its file present and empty, which `manifest-load` fills.
- `context/architecture/structure.md`, Modules, gains the rows of `extensions.rs` and of `extensions/manifest.rs`, the
  second saying what `manifest-load` puts there, as the table requires of an empty module.
- No caller changes: `ws init`, `ws prune`, and `ws status` keep their own membership tests until `membership-over-set`.

## Acceptance

- Component tests in `crates/core/tests/extensions.rs` over fixture workspaces, each under `adopt_extensions` `none`,
  `winter`, and `all` with the same answer:
  - a standalone with `extension` unset is in `extensions`, kind `Standalone`, with or without its checkout and with or
    without `winter-ext.toml` in it, `manifest` telling which; its source is `<root>/<name>`, or `<root>/<path>` with
    `path` set; its `config_dir` is the absolute `<root>/.winter/config/<name>`, and with `config_dir` set and pointing
    at a symbolic link, the link's target; its `prefix` is its entry's.
  - a standalone with `extension = false` is in `opted_out`, with `winter-ext.toml` in its checkout too.
  - a project whose `projects/<name>` holds `winter-ext.toml` is in `extensions`, kind `Project`, source
    `<root>/projects/<name>`, `prefix` `None`; with the file only in a feature worktree `<root>/<env>/<name>`, it is
    not.
  - manifest-less projects: with `load = "lazy"`, and with `entry` alone, each is in `context_only`; with
    `load = "none"`, and with neither key, each is in no list.
  - a project with `extension = false`, and a project declared `nested = true`, are in `opted_out`, after every
    opted-out standalone.
  - a repository declared as standalone and as project is one member, kind `Standalone`, source the standalone location:
    `extension = false` on either entry puts it in `opted_out`; a `load` and an `entry` set only on the project entry
    are its `load` and `entry`, and one set on both entries is the standalone entry's. With the standalone entry removed
    from the configuration, the next `resolve` answers by the project entry alone.
  - two standalones and two project extensions, one of each in the local file, are in `extensions` as the shared file's
    standalone, the local file's standalone, the shared file's project, the local file's project.
  - a directory named `winter-ext.toml` is no manifest: `manifest` is false and a project holding it is not in
    `extensions`.
- A component test with a `ReadFiles` that counts its calls: one `resolve` over two standalones, three projects, and one
  double declaration makes six `is_file` calls and no `read` call, and the fixture tree is byte-identical afterwards.
- A component test: `winter-ext.toml` added to a project's checkout after one `resolve` puts it in `extensions` on the
  next; `refresh_manifest` on an `Extension` whose source gained the file sets `manifest` true, and false once the file
  is removed.
- `cargo dev gate slice` exits 0.

## Out of scope

- `Contribution` and `adopts`: `adoption-gate`.
- `ws init`, `ws prune`, and `ws status` reading the set: `membership-over-set`.
- Reading the manifest: `manifest-load`.
- Calling `refresh_manifest` after a standalone's checkout: `epic:agent-ready-operation/harness-projection`.
