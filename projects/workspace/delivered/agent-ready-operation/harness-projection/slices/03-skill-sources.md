---
name: skill-sources
external: github:paul-gross/winter#590
depends-on:
  - harness-module
---

# Source skills, the skills root, and the frontmatter name guard

Builds the three reads every skill pass starts with: `skills_root`, which chooses an extension's source skills
directory, `source_skills`, which lists a source directory's skills and their installed names, and `name_offenders`, the
guard that refuses a `SKILL.md` whose frontmatter sets `name`. Builds [skills.md](../spec/skills.md), Domain
(`SourceSkill`, `source_skills`, `skills_root`, `name_offenders`, `GuardError`), the root of Projecting an extension's
skills, and its Frontmatter name guard. Part of `product:skill-discovery`, its source and naming bullets, and of
`engineering:projection-equivalence`, since install and drift inspection share these reads. `skills_root` takes the
declared `skills_dir` as the `Result<String, ConfigValue>` the manifest keeps, so it needs no extension type.

## Change

- `harness/skills.rs` holds `SourceSkill` and `source_skills`: the entries of a root that are directories with links
  followed and hold a file `SKILL.md`, sorted by entry name, each installed as the bare prefix when its name is the
  prefix and as `<prefix>-<entry name>` otherwise.
- `harness/skills.rs` holds `skills_root(files, source, declared)`: `declared` when given, else `skills` then
  `.claude/skills`, the first that is a directory under `source` with links followed, or `None`; a `declared` `Err`, a
  value that is not a string, is `Err` with that value's type, and no candidate is tried.
- `harness/skill_guard.rs` holds `name_offenders` and `GuardError` as skills.md, Frontmatter name guard, gives them: the
  text read as UTF-8 with universal newlines, the opening and closing `---` lines, the first non-empty `name:` value
  after trimming and one pair of matching quotes, and one message per offending skill naming its `SKILL.md` and the
  value.
- Each reads through `ReadFiles` alone and writes nothing; nothing calls them yet.

## Acceptance

- Unit tests of `source_skills` over `MemoryFiles` with prefix `kit`: entries `b`, `a`, `kit`, a file `c`, a directory
  `d` without `SKILL.md`, and a link `e` to a skill directory give `a` as `kit-a`, `b` as `kit-b`, `e` as `kit-e`, and
  `kit` as `kit`, in that order; a root that cannot be listed is the `io::Error`.
- Unit tests of `name_offenders`, one per row of the guard: no leading `---`; no closing line; `name:` with an empty
  value; `name: "x"` and `name: 'x'` reported as `x`; `name: "x'` reported with its quotes; an indented `name:` inside a
  nested mapping reported; a CRLF file read as LF; a skill whose `SKILL.md` cannot be read skipped; a `SKILL.md` that is
  not UTF-8 giving `NotUtf8` with its path; a root that cannot be listed giving `Io`.
- A unit test: offenders come back in `source_skills` order.
- Unit tests of `skills_root` over `MemoryFiles`: with `skills/` and `.claude/skills/` both present it answers
  `skills/`; with only `.claude/skills/`, that; with `declared` `Ok("own")` and `own/` absent, `None`, the defaults
  untried; a link to a directory is followed; with none present, `None`; `declared` an `Err` holding an integer is `Err`
  with the integer type.
- `cargo dev gate slice` exits 0.

## Out of scope

- What a pass does with an offender or a guard error: `skill-pass` and `workspace-skills`.
- What a pass or drift inspection does with an `Err` from `skills_root`: `skill-pass` and `skill-drift`.
