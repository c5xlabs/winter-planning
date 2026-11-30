---
name: log-probe-regex
external: github:paul-gross/winter#449
depends-on:
  - module-scaffold
---

# Log-probe patterns with their Python meaning

Adds to `services/tmux/status.rs` the Python dialect translation of a log probe's target and its compile with the
`fancy-regex` crate, from [observation-and-logs.md](../spec/observation-and-logs.md), Health probes. Delivers the
"preserve regex meaning" bullet of `product:tmux-observation`. A pattern the translation refuses is what
`declaration-violations` reports as `LogProbeRegex` and what `status` reads as unhealthy.

## Change

- `crates/core/Cargo.toml` and `Cargo.lock` gain `fancy-regex`; `context/architecture/structure.md` gains its row.
- The translation runs once per pattern, outside character classes and escapes, by the rows of the dialect table: `$`
  without `(?m)` becomes `(?=\n?\z)`, `\Z` becomes `\z`, `(?P=name)` becomes `\k<name>`, `{,n}` becomes `{0,n}`, a `[`
  inside a class, a class's `&&`, `--`, and `~~`, and a `{` that starts no valid quantifier are escaped.
- `(?a)`, `(?L)`, `(?u)`, and any construct the crate refuses are an error carrying the cause; nothing is compiled with
  another meaning.
- A compiled pattern is searched for anywhere in the text.
- The compile is `pub` and re-exported by name from `lib.rs`, as `tmux_log_pattern`, permanently, as
  sessions-and-launch.md, Visibility, gives; its first reader is `declaration-violations`.

## Acceptance

- Unit tests: `ready$` matches `"ready"` and `"ready\n"`, not `"ready\nmore"`; `(?m)ready$` matches `"ready\nmore"`;
  `done\Z` matches only at the end of the text.
- Unit tests: `(?P<w>a)(?P=w)` matches `"aa"`; `a{,2}b` matches `"b"` and `"aab"`; `[[]` matches `"["`; `[a&&b]` matches
  `"&"`; `a{x` matches `"a{x"`.
- Unit tests: `(?a)\w` is refused with a cause; a backreference, `(?=x)`, and `(?>a)` compile; `(?i)READY` matches
  `"ready"`, `(?s)a.b` matches `"a\nb"`, and `\d` matches a non-ASCII digit, as Python's `re` does.
- `cargo dev gate slice` exits 0.

## Out of scope

- Reading the log text a probe searches: `status`.
