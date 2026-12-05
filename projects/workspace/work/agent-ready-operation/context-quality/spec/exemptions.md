# Exemptions

The `[lint.ignore]` pass: the rules a scope's repositories and the workspace declare, the glob they match with, which
findings they suppress, and the `lint-ignore` findings the pass raises about itself. It runs once per scope, after every
check of that scope, over the flat finding list of [lint.md](./lint.md), Run; it never skips a check or narrows a
program's paths. The table's keys and their place in configuration are
[configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md)'s;
`config_file::read` and `config_merge::merge` are the ones that file's load uses. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/lint/ignore.rs — product:quality-scoped-exemptions, product:quality-exemption-accountability,
// engineering:quality-exemption-safety, decision:agent-ready-operation/context-quality/ignore-failure-severity
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct IgnoreRule {
    pub repo: String,             // the repository's name; "workspace" for the workspace's own files
    pub root: PathBuf,            // what the glob is relative to: a repository checkout, or the workspace root
    pub glob: String,
    pub check: Option<String>,    // None: every check
    pub origin: Option<Origin>,   // None: declared by `root`'s own winter-ext.toml
}
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Origin { pub table: String, pub key: String, pub spelled: String }  // the workspace's declaration
impl IgnoreRule { pub fn label(&self) -> String; }   // Labels, below; the only rule text either report shows

pub struct Outcome {
    pub kept: Vec<LintFinding>,
    pub ignored: Vec<(LintFinding, IgnoreRule)>,
    pub diagnostics: Vec<LintFinding>,   // source "core", check "lint-ignore"; reported after `kept`, never matched
}

// One per run: the stale-rule walk of each root is made once and kept for every later scope (ignore_service.py:198)
pub struct Exemptions<'f> { /* files, the resolved workspace root, the walk cache */ }
impl<'f> Exemptions<'f> {
    pub fn new(files: &'f dyn ReadFiles, root: &Path) -> Exemptions<'f>;
    pub fn apply(&mut self, findings: Vec<LintFinding>, scope: &LintScope) -> Outcome;
}

// Total: every pattern compiles or answers GlobError; neither panics nor ends the run
// (engineering:quality-exemption-safety)
pub struct PathGlob(fancy_regex::Regex);
// Apply's <cause>; wording under decision:functional-parity: the reference's re.error text adds a position in its
// translated regex (ignore_service.py:209-217), which this text drops
#[derive(Debug, thiserror::Error)]
pub enum GlobError {
    #[error("bad character range {low}-{high}")] Range { low: char, high: char },
    #[error("{0}")] Engine(String),   // the engine's error, as it Displays
}
pub fn compile(pattern: &str) -> Result<PathGlob, GlobError>;
impl PathGlob { pub fn matches(&self, relative: &str) -> bool; }   // an engine Err -> false: the finding is kept
```

## Interfaces

### Apply

```text
# reference: modules/lint/ignore_service.py:202-240
P          files.resolve(p) for each of scope.paths
load       repository rules, then workspace rules (below), with their diagnostics in the order raised
no rule    -> kept: every finding; ignored: none; diagnostics: load's
compile    each rule's glob; GlobError -> one warn diagnostic "unusable glob in <label> — <cause>", file
           rel(<rule.root>/winter-ext.toml), the repository remediation; the rule is dropped. The rest are live
match      per finding, in order:
             file None or "" -> kept; a fileless finding, a program's failure included, is never suppressed
             a := files.resolve(file when absolute, else <workspace root>/file)
             a file holding NUL -> kept: registered deviation, decision:reference-crashes: a `file` holding NUL makes the reference's
             Path.resolve() raise ValueError when any rule exists (ignore_service.py:717-723); here it is kept
             the first live rule, in rule order, whose check is None or equal to the finding's check, with a at or
             under rule.root and the glob matching a's relative text -> ignored with that rule; none -> kept
           relative text: the components under root joined by "/", "." for root itself
used       the set of rule values that suppressed a finding: equal rules share one entry
stale      after matching, per live rule in order, not in used (below)
```

### Repository rules

```text
# decision:agent-ready-operation/context-quality/check-source-precedence; reference: ignore_service.py:264-361
roots      per p in P, in order: owner(p), de-duplicated, first kept
owner(p)   c := files.resolve(p when files.is_dir(p), else its parent); loop: c/winter-ext.toml is a file -> c;
           c == the resolved workspace root, or c has no parent -> none; c := parent of c
per root c:
  read     config_file::read(files, c/winter-ext.toml): Err -> one fail diagnostic "cannot read winter-ext.toml —
           <cause>" and no rule from c
           registered deviation, decision:reference-crashes: a manifest that is not UTF-8 ends the reference with a
           UnicodeDecodeError (core/internal/tomllib_config_file_reader.py:18-23); here it is this fail
  lint     table["lint"] not a table -> nothing more    # `lint = "x.sh"` is the script form
           each key outside {ignore, scripts}, sorted -> warn "unknown key `lint.<k>` — expected one of `ignore`,
           `scripts`"
  ignore   absent -> nothing more; not a table -> warn "`lint.ignore` must be a table", nothing more
           each key outside {checks, paths}, sorted -> warn "unknown key `lint.ignore.<k>` — expected one of
           `checks`, `paths`"
  repo     table["name"] when a non-empty string, else c's final component
  rules    globs(ignore.paths, "lint.ignore.paths") -> IgnoreRule { repo, root: c, glob, check: None, origin: None }
           checks absent -> none; not a table -> warn "`lint.ignore.checks` must be a table of check names"; else per
           check, sorted: globs(value, "lint.ignore.checks.<check>") -> the same with check: Some(check)
```

### Workspace rules

```text
# reference: ignore_service.py:365-644
read       config_file::read of <root>/.winter/config.toml, then of .winter/config.local.toml; the first Err -> one
           fail diagnostic "cannot read <that file, root-relative> — <cause>" and no workspace rule
           config_merge::merge(shared, local): `lint` is replaced whole and project_repository appended, as the
           reference's overlay; the load of lint.md accepted the same files, so its Err is read as that first Err
lint       as the repository's, with workspace diagnostics; ignore keys {checks, paths, repo, repos}: each other,
           sorted -> warn "unknown key `lint.ignore.<k>` — expected one of `checks`, `paths`, `repo`, `repos`"
own        globs(ignore.paths, "lint.ignore.paths") -> ws(root, "workspace", "lint.ignore", glob, None)
           check_globs(ignore, "lint.ignore") -> ws(root, "workspace", "lint.ignore", glob, Some(check))
known      per table entry of the merged project_repository array: `name` when a non-empty string; else `url` when a
           non-empty string: every trailing "/" removed, the part after its last "/", a trailing ".git" removed
named      ignore.repos when a string; its non-empty strings when an array; the keys of ignore.repo when a table
dirs       per p in P relative to the resolved root, at most its first two components, in order: a component in
           known ∪ named whose directory <root>/<components so far> files.is_dir -> dirs[component] += that
           directory, once, and stop; else the next component
           # depth 2 reaches <repo>, <env>/<repo>, and projects/<repo>; a same-named file under --changed does not
           # a declared name whose checkout the scope does not reach has no entry: no rule and no message
repos      globs(ignore.repos, "lint.ignore.repos", noun "repo name"); per name, in order: unknown(name,
           "lint.ignore.repos") -> next; per d of dirs[name]: ws(d, name, "lint.ignore", "**", None, key "repos",
           spelled name)
repo       absent -> done; not a table -> warn "`lint.ignore.repo` must be a table keyed by repo name", done
           per name, sorted; t := lint.ignore.repo."<name>":
             not a table -> warn "`<t>` must be a table", next
             each key outside {checks, paths}, sorted -> warn "unknown key `<t>.<k>` — expected one of `checks`,
             `paths`"
             unknown(name, t) -> next
             globs(entry.paths, "<t>.paths"); check_globs(entry, t); per d of dirs[name]: ws(d, name, t, glob, None)
             for each path glob, then ws(d, name, t, glob, Some(check)) for each checked glob
unknown    known non-empty and name not in it -> warn "`<table>` names `<name>`, which is not a declared project
           repository", true; an empty known accepts every name
ws(...)    IgnoreRule { repo, root, glob, check, origin: Origin { table: t, or "<t>.checks" with a check;
           key: the given key, else "paths" without a check, else the check; spelled: the given text, else glob } }
```

### Values

```text
# reference: ignore_service.py:537-557,646-701
globs(raw, key, noun = "glob")
  absent                    -> none
  a string                  -> it, when non-empty; "" -> warn "`<key>` contains an empty <noun>"
  an array                  -> its non-empty strings, in order; each other item -> warn "`<key>` contains a
                               non-<noun> entry <config_model::config_value(item)>"
  anything else             -> warn "`<key>` must be a <noun> or a list of <noun>s"
check_globs(table, name)    checks absent -> none; not a table -> warn "`<name>.checks` must be a table of check
                            names"; else per check, sorted: (check, glob) for each of
                            globs(value, "<name>.checks.<check>")
repository diagnostic       file rel(<c>/winter-ext.toml); remediation "Fix the ignore declaration — as written it
                            suppresses nothing."
workspace diagnostic        file ".winter/config.toml", also for config.local.toml; remediation "Fix the declaration
                            or remove it. A rule winter cannot read suppresses nothing."
rel(x)                      x relative to the resolved workspace root, "/"-joined; x as given when outside
severity                    unreadable file: fail; every other diagnostic, stale rules included: warn; a diagnostic
                            never suppresses and is never suppressed
```

### Labels

| Rule                 | Label                                           |
| -------------------- | ----------------------------------------------- |
| repository, no check | `<repo> [lint.ignore] paths = "<glob>"`         |
| repository, check C  | `<repo> [lint.ignore.checks] C = "<glob>"`      |
| workspace (origin O) | `workspace [<O.table>] <O.key> = "<O.spelled>"` |

`repos = ["vendored"]` labels as `workspace [lint.ignore] repos = "vendored"`, and
`[lint.ignore.repo."api".checks] file-size = ["x/**"]` as `workspace [lint.ignore.repo."api".checks] file-size = "x/**"`
(modules/lint/models.py:94-106).

### Glob

```text
# product:quality-scoped-exemptions, engineering:quality-exemption-safety; reference: ignore_service.py:62-148
text     \A(?s:<parts>)\z, compiled by fancy_regex::RegexBuilder with delegate_size_limit(usize::MAX), so no size
         limit refuses a pattern Python's re compiles: parity (a pattern of 200 000 "?" compiles, fancy-regex 0.17)
         an engine error -> GlobError::Engine, reported as Apply's "unusable glob" warn, the reference's re.error
         path; no known pattern reaches it, and it keeps compile total
parts    pattern split at "/", per segment s at index k:
           "**", k = 0, only segment   ->  .*
           "**", k = 0                 ->  (?:.*/)?
           "**", k > 0                 ->  (?:/.*)?        # absorbs the "/" before it: a/** matches a
           else: "/" first when k > 0, unless k = 1 and segment 0 is "**"; then the segment's pieces
pieces   *  -> [^/]*      ?  -> [^/]      [  -> a class, below      any other character c -> \x{<hex of c>}
class    at "[" (index b): i := b + 1; "!" at i -> i += 1; "]" at i -> i += 1; e := the first "]" at or after i;
         none -> "[" is the literal \x{5b}, the scan resumes at b + 1
         body := s[b+1 .. e]; negated when it starts "!", which is dropped; a leading "^" is otherwise a member
         members, left to right: x "-" y with y present -> the range x..=y, y < x -> GlobError::Range;
         x "-" at the body's end -> x and "-"; otherwise x alone. Every member is written \x{<hex>}, so no text of
         the pattern reads as a set operation or an escape
         # GlobError::Range is parity: Python's re rejects a backwards range, so the reference's re.error branch,
         # which it calls unreachable, reports it (ignore_service.py:214-225)
         -> [ "^" when negated, then the members ], resuming at e + 1
         # a class matches one character of any kind: a negated one, or a range spanning "/", matches "/" too
```

```text
# engineering:quality-exemption-safety's property test: every pattern of 0 to 4 characters over "[", "]", "!", "^",
# "-", "*", "?", "/", "\\", ".", "a", "z", and "é", 30 941 in all, enumerated exhaustively, so no random draw is
# needed; each answers a PathGlob or a GlobError and none panics
```

| Pattern      | Matches                     | Does not match   |
| ------------ | --------------------------- | ---------------- |
| `results/*`  | `results/a.md`              | `results/a/b.md` |
| `results/**` | `results`, `results/a/b.md` | `resultsx`       |
| `**/a.md`    | `a.md`, `x/y/a.md`          | `xa.md`          |
| `a/**/b`     | `a/b`, `a/x/y/b`            | `ab`             |
| `a[!x]b`     | `a/b`, `ayb`                | `axb`            |
| `[z-a]`      | GlobError::Range            |                  |

### Staleness

```text
# product:quality-exemption-accountability; reference: ignore_service.py:740-836
per live rule, in order, not in used:
  covered  the entries of walk(rule.root) whose relative text the glob matches
  none     -> warn "stale ignore rule — <label> matches no file in the repo"
  some e of covered is at or under some p of P, compared lexically -> warn "stale ignore rule — <label> suppressed no
           finding"
  else     nothing: the rule's content was outside the run
  finding  source core, check lint-ignore, no line; file rel(<root>/winter-ext.toml) for a repository rule,
           ".winter/config.toml" for a workspace rule, wherever declared; remediation "Delete the rule. An ignore
           that suppresses nothing is a false claim about the repo."
walk(r)    made once per r for the run: a stack from r; per directory popped, each of its entries (files.entries; one
           that cannot be listed adds nothing): record (relative text, r/…/name), files and directories alike; push
           it when its name is not in PRUNE, read_link says it is no symbolic link, and files.is_dir
           # a linked directory is recorded and never descended, so the walk ends on any tree, a link cycle
           # included; PRUNE is builtin-checks.md's set
```
