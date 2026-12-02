---
name: manifest-load
external: github:paul-gross/winter#568
depends-on:
  - extension-set
  - epic:parallel-workspaces/component-runtime
code:
  - winter-workspace/crates/core/src/termination.rs::RepoMessage
---

# Read `winter-ext.toml` into the manifest every reader sees

Fills `crates/core/src/extensions/manifest.rs` with `ExtensionManifest`, `load`, and `ManifestError` with every variant
but `ExcludesDeclaration`, and adds `RepoMessage::Manifest`. Builds
[extension-manifest.md](../spec/extension-manifest.md) System, Domain apart from the excludes types, Top-level keys, the
`[hooks]` row of Tables, Prefix resolution, Removed keys, and Failure handling's order up to `Load`. Delivers the
manifest bullets of `product:extension-inventory`: declarations of context load, skill and agent roots, hooks, checks,
and dependencies are read without running them; a removed provider or provision key fails naming the key; a failed load
is a typed error, never an empty manifest. Delivers `engineering:manifest-validation` for path-bearing declarations and
the prefix, under `decision:agent-ready-operation/extension-declarations/manifest-policy` and its registered deviations,
and `engineering:typed-outcomes` for the error. A `[hooks]` that is not a table fails the load under
`decision:reference-crashes`. `RepoMessage::Manifest` lands here, ahead of the readers of the consumer epics that build
it, as changes.md, An error, allows.

## Change

- `ExtensionManifest` holds the fields of extension-manifest.md, Domain. `load(files, extension, present)`:
  - `present` false reads nothing and answers the defaults of Top-level keys, the prefix resolved from the entry and the
    catalog name and checked as for a manifest that is present.
  - `present` true reads `<source>/winter-ext.toml` through `ReadFiles::read`. A read error, a file gone when it is read
    (System, gone), or text that is not TOML fails as `File`, its cause rendered as the configuration's `FileCause`
    renders.
  - each key as Top-level keys and the `[hooks]` row state; an unknown top-level key or `[hooks]` key is ignored without
    a message. `[excludes]` is not read yet: `exclude_paths` and `exclude_space_kinds` stay empty until
    `manifest-excludes`.
  - the prefix by Prefix resolution, non-empty in Python's sense; a manifest `prefix` or `name` that is reached, is
    non-empty, and is not a string, and a resolved prefix that is empty, `.`, `..`, or holds `/` or `\`, fail as
    `PrefixInvalid`.
  - a string `skills_dir` or `agents_dir` that is absolute, has a `..` segment, or whose path under the source, every
    link followed through `ReadFiles::resolve`, lies outside the resolved source, fails as `SourceDirEscape`. A
    non-string value loads and is kept as declared, as the `Err` of Domain carrying it.
  - a `hooks` that is not a table fails as `HooksNotTable` when it is non-empty in Python's sense, and is no hooks when
    it is `false`, `0`, `0.0`, `""`, or `[]`.
  - `provides`, `implements`, `orchestrate_services`, `service`, then `provision`: the first present, whatever its
    value, fails as `RemovedKey`.
  - the first failure wins, in Failure handling's order: `File`, `PrefixInvalid`, `SourceDirEscape` (`skills_dir`
    first), `HooksNotTable`, `RemovedKey`, `Load`.
  - `load` takes `&dyn ReadFiles` alone, writes nothing, starts no program, and keeps nothing between calls.
- `overlap(a, b)` answers Prefix resolution's overlap: equal, or one starts with the other followed by `-`.
- `ManifestError`, `RemovedManifestKey`, and `SourceDirKey` are `thiserror` enums deriving `Clone` and `Eq`, so
  `RepoMessage` keeps both. The two `RemovedKey` messages say what Removed keys gives them: the four provider keys, that
  service providers are built in and that the extension's repository entry can be removed; `provision`, that
  provisioning is declared in the workspace configuration's `[provision]` table. Each other message names the key or
  value it carries.
- `crates/core/src/termination.rs`: `RepoMessage` gains `Manifest(ManifestError)`, rendered as the error's message.
- `lib.rs` re-exports `ExtensionManifest`, `ManifestError` with the types its variants carry, `load` under a name that
  does not clash, and `overlap`, by name.
- `context/architecture/structure.md`, Modules: the row of `extensions/manifest.rs` says what it holds.

## Acceptance

- Unit tests over `MemoryFiles`, one per rule:
  - absent: `present` false makes no `read` call; an empty file answers the same manifest. That manifest's `prefix` is
    the entry's `prefix`, else the catalog name; `skills_dir`, `agents_dir`, `doctor`, `description`, and `load` are
    `None`; `hooks`, `lint`, and `requires` are empty.
  - `File`: `present` true with no file, a directory named `winter-ext.toml`, and `name = [` each fail as `File`.
  - `description`: `""` is `None`. `doctor`: `""`, `3`, and `[]` are `None`, with no error.
  - `lint`: `"a.sh"` is `["a.sh"]`; `["a.sh", "", 3]` is `["a.sh"]`; a table with `scripts = ["b.sh"]` and a
    `[lint.ignore]` is `["b.sh"]`; `3` is `[]`.
  - `requires`: `"x"` is `[]`; `["a", "", 1]` is `["a"]`.
  - `load`: `"eager"` and `"lazy"` are read; `""` is `None`; `"none"`, `"never"`, and `1` fail as `Load` carrying the
    value.
  - `skills_dir = 3` loads as an `Err` whose type is integer; `"sub/skills"` loads as `Ok("sub/skills")` and `""` as
    `Ok("")`.
  - `[hooks]`: string values, `""` included, are kept in file order with an unknown string key; a non-string value is
    dropped; `hooks = false`, `""`, `0`, `0.0`, and `[]` are no hooks; `hooks = "x"`, `1`, `true`, and `[1]` fail as
    `HooksNotTable` carrying the found type.
  - Prefix resolution: each step wins over the next; a workspace `prefix = ""` falls through; a manifest `prefix` of
    `""`, `0`, `false`, `[]`, or `{}` falls through to `name`; a manifest `prefix = 3`, and `name = true` with no
    prefix, fail as `PrefixInvalid`; `name = true` under a string `prefix` loads; resolved `a/b`, `a\b`, `.`, and `..`
    fail as `PrefixInvalid`, a workspace `prefix = "a/b"` with `present` false included; a standalone with
    `path = "elsewhere"` and no prefix resolves to its catalog name.
  - `overlap`: `kit`/`kit`, and `kit`/`kit-x` and `kit`/`kit-`, both orders, overlap; `kit`/`kitx` and `kit-x`/`kit-y`
    do not.
  - `SourceDirEscape`: `skills_dir` `/abs`, `a/../b`, and `..` fail with key `SkillsDir`; `agents_dir` `/abs` fails with
    key `AgentsDir`; a `skills_dir` naming a link inside the checkout whose target is outside it fails; one whose target
    is inside it loads.
  - Removed keys: each of `[provides]`, `[implements]`, `orchestrate_services`, `[[service]]`, and `[provision]` alone
    fails as `RemovedKey` naming it, `provides = false` included; `[provides]` with `[[service]]` fails naming
    `Provides`, and `[[service]]` with `[provision]` naming `Service`.
  - unknown keys: `colour = 1` and `[hooks] on_other = "x.sh"` load with no error.
  - order, one manifest per adjacent pair: `PrefixInvalid` over `SourceDirEscape`, a bad `skills_dir` over a bad
    `agents_dir`, `SourceDirEscape` over `HooksNotTable`, `HooksNotTable` over `RemovedKey`, `RemovedKey` over `Load`.
  - no cache: two loads around a rewrite of the file answer each content.
- A unit test in `termination.rs`: `RepoMessage::Manifest` renders the message of the `ManifestError` it carries, and
  two equal messages compare equal.
- A component test over a fixture checkout on disk: a `skills_dir` through a real symbolic link to a directory outside
  the checkout fails as `SourceDirEscape`, and the tree is byte-identical afterwards.
- `cargo dev gate slice` exits 0.

## Out of scope

- `[excludes]` and `ExcludesDeclaration`: `manifest-excludes`.
- What each reader does with a failed load, and the readers that fail on a non-string `skills_dir` or `agents_dir`: the
  consumer epics, as Failure handling's informative table names them.
- Checking that a `doctor` or `lint` script exists, and `[lint.ignore]`:
  `epic:agent-ready-operation/executable-extensions`.
