---
name: ignore-staleness
external: github:paul-gross/winter#723
depends-on:
  - ignore-rules
  - extractability
---

# Warn of `[lint.ignore]` rules that match no file or suppressed nothing

Adds the stale-rule pass and its per-run walk cache to `Exemptions` in `lint/ignore.rs`, and builds the Staleness
section of [exemptions.md](../spec/exemptions.md). Delivers the stale-rule bullet of
`product:quality-exemption-accountability`: a rule that matches no file in its repository, or that suppressed nothing
though content it covers was checked, is a `lint-ignore` warning, and a rule whose content was outside the run says
nothing. Delivers the walk half of `engineering:quality-exemption-safety`: the walk records a symbolic link to a
directory without descending it, so it ends on any tree. A stale rule is a `warn` under
`decision:agent-ready-operation/context-quality/ignore-failure-severity`. The walk skips `PRUNE` of `extractability`.

## Change

- After matching, `apply` takes each live rule, in order, when no rule equal to it suppressed a finding; each such rule,
  duplicates included, is judged on its own. With no entry of its root's walk matching the glob it adds
  `stale ignore rule — <label> matches no file in the repo`; with a matching entry at or under a scope path, compared
  lexically, it adds `stale ignore rule — <label> suppressed no finding`; otherwise nothing.
- Each stale finding has source `core`, check `lint-ignore`, no line, the remediation
  `Delete the rule. An ignore that suppresses nothing is a false claim about the repo.`, and the file
  `<root>/winter-ext.toml` relative to the workspace root for a repository rule, or `.winter/config.toml` for a
  workspace rule wherever it is declared.
- The walk of a root records files and directories alike and descends a directory that is not in `PRUNE` and is not a
  symbolic link; an entry list that cannot be read adds nothing. `Exemptions` keeps each root's walk for the rest of the
  run.
- The `lint/ignore.rs` row of `context/architecture/structure.md` gains the `lint::builtin` call for `PRUNE`.

## Acceptance

- Component tests (`workspace:component-test`) in the fixture of `ignore-rules` with `projects/api/fixtures/a.md`
  present and the scope `repo: api`:
  - `paths = "old/**"` with no `old` entry gives the `warn`
    `stale ignore rule — api [lint.ignore] paths = "old/**" matches no file in the repo`, file
    `projects/api/winter-ext.toml`;
  - `paths = "fixtures/**"` with no finding under `fixtures/` gives
    `stale ignore rule — api [lint.ignore] paths = "fixtures/**" suppressed no finding`; with one such finding it gives
    no stale warning, and neither does `paths = ["fixtures/**", "fixtures/**"]`.
- A component test of a workspace rule `[lint.ignore] paths = "notes/**"` declared in `config.local.toml` with
  `notes/a.md` present: the scope `repo: web` gives no stale warning; a `--changed` scope whose paths hold
  `<root>/notes/a.md` and no finding gives, with file `.winter/config.toml`:
  `stale ignore rule — workspace [lint.ignore] paths = "notes/**" suppressed no finding`.
- A component test: a rule `paths = "loop"` in a checkout holding `loop`, a symbolic link to `.`, terminates and gives
  the `suppressed no finding` warning, not the `matches no file` one.
- A component test: two `apply` calls on one `Exemptions`, with `projects/api/old/x.md` created between them, both give
  the `matches no file` warning for `paths = "old/**"`.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).
