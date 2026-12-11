---
name: ignore-glob
external: github:paul-gross/winter#718
depends-on:
  - lint-scopes
code:
  - winter-workspace/crates/dev/src/architecture.rs::COMMAND_FILE_NAMES
---

# Compile `[lint.ignore]` path patterns into total matchers

Adds `crates/core/src/lint/ignore.rs` with `PathGlob`, `GlobError`, `compile`, and `PathGlob::matches`, as
[exemptions.md](../spec/exemptions.md), Domain, gives them, and builds its Glob section. Delivers the pattern bullet of
`product:quality-scoped-exemptions`: a pattern is matched against the path within its repository, `*` and `?` stay in
one directory, and `**` spans any number. Delivers the compilation half of `engineering:quality-exemption-safety`: any
pattern text compiles to a matcher or a `GlobError`, never a panic. `GlobError::Range` is the reference's refusal of a
backwards range; no size limit refuses a pattern the reference compiles, and `GlobError::Engine` keeps `compile` total.
Builds on the `lint` module of `lint-scopes`. Nothing outside the tests calls `compile` until `ignore-rules`.

## Change

- `lint.rs` declares `pub(crate) mod ignore;`.
- `compile` translates a pattern segment by segment into `\A(?s:<parts>)\z` and compiles it with
  `fancy_regex::RegexBuilder` under `delegate_size_limit(usize::MAX)`: `**` as the only segment, as the first, and as a
  later one; `*`, `?`, and classes with `!` negation, a leading `]`, ranges, and a trailing `-`, every member written
  `\x{<hex>}`; an unclosed `[` is a literal. A backwards range is `GlobError::Range`; an engine refusal is
  `GlobError::Engine`.
- `PathGlob::matches` answers false when the engine answers an error.
- `COMMAND_FILE_NAMES` gains `"lint::ignore"`, its exact-list unit test one name longer; the `lint.rs` row of
  `context/architecture/structure.md` gains the `ignore` child. `context/architecture/structure.md` gains a
  `lint/ignore.rs` row naming what this slice lands, toward the row of [lint.md](../spec/lint.md), Domain, and its
  `fancy-regex` row gains the glob of exemptions.md.
- `lib.rs` re-exports `PathGlob`, `GlobError`, and `compile` by name, `compile` as `compile_glob` (lint.md, Domain), so
  the library has no dead code before `ignore-rules` calls them, as `lint-scopes` does for its entries.

## Acceptance

- Unit tests (`workspace:unit-test`) of every row of exemptions.md's Glob table: `results/*` matches `results/a.md` and
  not `results/a/b.md`; `results/**` matches `results` and `results/a/b.md` and not `resultsx`; `**/a.md` matches `a.md`
  and `x/y/a.md` and not `xa.md`; `a/**/b` matches `a/b` and `a/x/y/b` and not `ab`; `a[!x]b` matches `a/b` and `ayb`
  and not `axb`; `[z-a]` answers `GlobError::Range { low: 'z', high: 'a' }`.
- Unit tests: `**` matches `.` and `x/y`; `a?c` matches `abc` and not `a/c`; `a[b` matches the text `a[b`; `[]a]`
  matches `]` and `a`; `[^a]` matches `^` and `a` and not `b`; `[a-]` matches `-`; `a.b` does not match `axb`; `a\b`
  matches the text `a\b`.
- A property test (`workspace:unit-test`) over every pattern exemptions.md, Glob, enumerates: each answers a `PathGlob`
  or a `GlobError`, and none panics.
- A unit test: a pattern of 50 000 `?` compiles and matches a name of 50 000 characters.
- The architecture tests (`workspace:architecture`) pass with the `lint::ignore` name and row.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- The rules, their labels and diagnostics, and the matching of findings: `ignore-rules`.
