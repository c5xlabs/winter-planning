---
name: manifest-excludes
external: github:paul-gross/winter#569
depends-on:
  - manifest-load
---

# Read `[excludes]` and fail a malformed one as its own kind

Adds the `[excludes]` table to the manifest load: `ExcludesFault`, `ExcludesPathFault`,
`ManifestError::ExcludesDeclaration`, and the reading of `paths` and `space_kinds` into `exclude_paths` and
`exclude_space_kinds`. Builds the excludes types of [extension-manifest.md](../spec/extension-manifest.md), Domain, the
`[excludes]` row of Tables, the `[excludes]` section, and the last place of Failure handling's order. Delivers the
excludes declarations of `product:extension-inventory` and its rule that a malformed `[excludes]` is its own kind, and
`engineering:manifest-validation` for exclude paths, under
`decision:agent-ready-operation/extension-declarations/manifest-policy`. The kind lets a reader match
`RepoMessage::Manifest(ManifestError::ExcludesDeclaration(_))` and fail its run where it fails no other manifest error.

## Change

- `load` reads `[excludes]` after every other key, so `ExcludesDeclaration` is the last failure of Failure handling's
  order. Absent, it declares nothing; present, it is checked in the order the `[excludes]` section gives, and the first
  broken rule fails the whole manifest as `ExcludesDeclaration` carrying one `ExcludesFault`.
- A valid `paths` entry is normalised to one leading `/`; `paths` and `space_kinds` are each de-duplicated in order.
- `ExcludesFault` and `ExcludesPathFault` derive `Clone` and `Eq`, as `ManifestError` does; each message names the
  field, value, or fields it carries.
- `lib.rs` re-exports `ExcludesFault`, `ExcludesPathFault`, and `ExcludesKey` by name, with `ManifestError`.

## Acceptance

- Unit tests over `MemoryFiles`, one per fault:
  - `excludes = "x"` and `excludes = false` fail as `NotTable` carrying the found type.
  - `[excludes]` with `paths`, `other`, and `extra` fails as `UnknownFields` listing `extra, other`.
  - `paths = "a"` fails as `NotStringList` for `paths`; `paths = []` with `space_kinds = 1` fails for `space_kinds`;
    `paths = "a"` with `space_kinds = 1` fails for `paths`.
  - `paths` entries `""` and `1` fail as `PathEmpty`.
  - one `paths` entry per path rule fails with its `ExcludesPathFault`: `"a\nb"`, `"a\rb"`, and `"a\u0000b"` as
    `ControlCharacter`; `"!a"` as `Negated`; `"#a"` as `Comment`; `"~/a"`, `"\\a"`, `"C:a"`, and `"//a"` as
    `HomeDriveOrUnc`; `"a/../b"` and `"/.."` as `ParentSegment`; `"/"`, `"."`, `"/./"`, and `"./"` as `RootOnly`.
  - `"!#a"` fails as `Negated`, and `"!a\n"` as `ControlCharacter`, by the rule order.
  - `space_kinds` entries `"a/b"`, `".a"`, `""`, and `1` fail as `SpaceKind`; `"a.b_c-1"` loads.
- A unit test: `paths = ["a", "/a", "b/c", "a"]` loads as `["/a", "/b/c"]`, and `space_kinds = ["x", "y", "x"]` as
  `["x", "y"]`.
- A unit test: a manifest with `load = "never"` and a malformed `[excludes]` fails as `Load`; one with only the
  malformed `[excludes]` fails as `ExcludesDeclaration`.
- A unit test: `RepoMessage::Manifest` of an `ExcludesDeclaration` matches
  `RepoMessage::Manifest(ManifestError::ExcludesDeclaration(_))` and no other `ManifestError` does.
- `cargo dev gate slice` exits 0.

## Out of scope

- The exclude lines an extension's block gains from these declarations, and the run that fails on `ExcludesDeclaration`:
  `epic:agent-ready-operation/extension-management`.
