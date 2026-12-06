---
name: file-size
external: github:paul-gross/winter#720
depends-on:
  - extractability
---

# The `file-size` check measures Markdown in effective bytes against the injected and reference thresholds

Adds `file_size` and `effective_bytes` to `lint/builtin.rs`, with the injected set and the gitignore filter, as
[builtin-checks.md](../spec/builtin-checks.md), Domain, gives them, and builds its file-size section. Delivers the
`file-size` bullet of `product:quality-check-catalog`: effective bytes, the injected threshold for a file eagerly
imported from the workspace root and the reference threshold otherwise, both from `[core_checks.file_size]` of
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md),
and no measure of a walked file git ignores, keeping a file when git cannot answer. The `git` calls are the read-only
children of `engineering:quality-read-authority`; the check runs in process under `engineering:quality-builtin-checks`.
Comparing ignored paths as bytes, and `char::is_alphanumeric` in the rule-character collapse, follow
`decision:functional-parity`. The three Debug records and the Warning record are those of [lint.md](../spec/lint.md),
Domain. Builds on the walk, `PRUNE`, `CORE`, and `IMPORT` of `extractability`.

## Change

- `effective_bytes` turns each run of white space into one space, then each run of four or more equal characters that
  are not alphanumeric into three, and answers the UTF-8 length.
- The injected set starts from `AGENTS.md`, `AGENTS.winter.md`, and `CLAUDE.md` at the root and follows each `IMPORT`
  target that is a file, each file once, with no fence, marker, or owner rule.
- `file_size` collects candidates once each by resolved path: an explicit `.md` file as given, unfiltered, and the walk
  of a directory, filtered by `git check-ignore` in batches of 500 when the directory is its own git top. It measures
  each and reports one `fail` with file and no line when the effective size exceeds the threshold, compared as `i128`,
  with the message and remediation of the spec. An unreadable or vanished file is skipped.
- A directory whose git top is another, or a top git cannot report, leaves its candidates unfiltered with one Debug
  record; a `check-ignore` batch that fails leaves the batch whole with one Warning record written even with logging
  unswitched; an ignored line that cannot be unquoted keeps its candidate with one Debug record. The filter ends with a
  Debug record of the count it dropped.
- The `lint/builtin.rs` row of `context/architecture/structure.md` gains `file_size`, `effective_bytes`, and the `git`
  call, toward lint.md's row.
- `lib.rs` re-exports `file_size` and `effective_bytes` by name for the component tests, as `lint-scopes` does.

## Acceptance

- Unit tests (`workspace:unit-test`) of `effective_bytes`: `a  \n\t b` is 3; `=====` is 3; `aaaaa` is 5; `é` is 2;
  `a\u{1c}b` is 3; the empty text is 0.
- Unit tests of the unquoting: `"a\303\251.md"` gives the bytes of `aé.md`; `"a\tb"` gives a tab; `"a\qb"`, `"a\"`,
  `"x`, and `"` cannot be unquoted.
- Component tests (`workspace:component-test`) with `[core_checks.file_size]` `injected_bytes = 10` and
  `reference_bytes = 20`, a root `AGENTS.md` holding `@projects/api/eager.md`, and the scope path `<root>/projects/api`,
  a git repository: `eager.md`, 15 letters and a newline, fails with the message
  `projects/api/eager.md: 16 effective bytes (16 raw) exceeds the injected threshold of 10 effective bytes` and a
  remediation ending `under [core_checks.file_size] injected_bytes.`; an unimported `plain.md` of the same text gives
  nothing; an unimported `long.md` of 25 letters and a newline fails against the reference threshold of 20 with a
  remediation ending `reference_bytes.`. Each finding has source `core`, check `file-size`, and no line.
- A component test: with both thresholds `-1`, every Markdown file in scope fails, an empty one included.
- A component test: a file the checkout's `.gitignore` names, one whose name is `é.md` and ignored, and one under
  `node_modules/` are not measured when found by the walk; the ignored file given as an explicit path is measured.
- A component test: a scope path that is a subdirectory of a repository is not filtered, so its ignored file is
  measured, and with the log switched to Debug stderr holds
  `<top> is not its own git toplevel; leaving <n> candidate(s) unfiltered`.
- A component test with a stand-in git in the tree's `bin/` that answers `rev-parse --show-toplevel` with the top and
  whose `check-ignore` exits 128 with stderr `boom`: every candidate is measured, and with the log at its default
  threshold stderr holds `git check-ignore failed in <top> (exit 128): <n> candidate(s) left unfiltered: boom`.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Reading `[core_checks.file_size]`: delivered by `epic:parallel-workspaces/workspace-configuration`.
- Passing the scope's paths and the configured limits to the check: `lint-run`.
