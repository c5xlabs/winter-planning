# Built-in checks

The three checks reported under source `core`: `extractability`, `file-size`, and `required-services`. Each runs in
process over one scope and returns its findings, empty when it found nothing; [lint.md](./lint.md), Run, wraps each
check's findings in one `LintCheckOutcome` of source `core`. `LintFinding`, `LintCheckOutcome`, and `CheckStatus` are
invocation-contract.md's, Check results. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of
`winter-workspace` at `b57b020`, or under `tools/winter-lint/` where marked.

invocation-contract.md is
[../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md),
dependency-graph's spec [../../dependency-graph/spec.md](../../dependency-graph/spec.md), provider-contract.md
[../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
and configuration-model.md
[../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md).

## Domain

```rust
// crates/core/src/lint/builtin.rs — product:quality-check-catalog, engineering:quality-builtin-checks,
// decision:agent-ready-operation/context-quality/builtin-checks. No bundled script, interpreter, or second `winter`.
pub const CORE: &str = "core";

// adjacency: graph.adjacency() of the Graph lint.md binds once per run (dependency-graph spec); the Graph's
// `skipped` is not reported, as the reference's `graph --json` child wrote its warnings to a stderr nobody read
// (tools/winter-lint/extractability.py:146-167)
pub fn extractability(files: &dyn ReadFiles, root: &Path, adjacency: &BTreeMap<&str, &[String]>,
    paths: &[PathBuf]) -> Vec<LintFinding>;
pub fn file_size(files: &dyn ReadFiles, programs: &dyn RunPrograms, diagnostics: &mut Diagnostics<'_>,
    root: &Path, limits: &FileSizeLimits, paths: &[PathBuf]) -> Vec<LintFinding>;
// decision:workspace-provision-handlers, decision:builtin-service-providers: the workspace file and the built-in
// providers only; no extension manifest is read
pub fn required_services(dispatch: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>) -> Vec<LintFinding>;
pub fn effective_bytes(text: &str) -> usize;

// crates/core/src/services.rs — shared edit: `service catalog`'s merge (provider-contract.md, Command entries) moves
// here from services/commands.rs, beside `declared_index`, pub(crate) and unchanged: "workspace/<n>" per name,
// sorted, then "*/<n>", sorted; an Err entry gives nothing
pub(crate) fn catalog(index: &ProviderIndex<'_>) -> Vec<String>;
```

Python text rules the checks keep: `checks::lines` and `checks::strip` of `checks.rs`, made `pub(crate)`, split as
`str.splitlines` and strip as `str.strip`; "white space" below is that strip's set, Rust white space and U+001C to
U+001F. A file's text is its bytes read as UTF-8 with U+FFFD for invalid sequences. Each `rel(f)` is `files.resolve(f)`
relative to `files.resolve(root)`, `/`-joined, or `f` as given when outside.

### Markdown walk

Both content checks collect Markdown with this walk; `PRUNE` is `.git`, `.venv`, `node_modules`, `__pycache__`,
`.mypy_cache`, `.ruff_cache`.

```text
# reference: tools/winter-lint/extractability.py:259-276; modules/lint/core_lint_service.py:182-212 (os.walk)
walk(top)    top's entries in `entries` order: each that is no directory, links followed, and whose name ends ".md";
             then each directory entry, in the same order, whose name is not in PRUNE and which read_link says is no
             symbolic link, walked the same way. A directory that cannot be listed, or a top that is none, adds nothing
             # a linked directory is never descended; a dangling link named *.md is a candidate
```

## Interfaces

### extractability

````text
# reference: tools/winter-lint/extractability.py:52-438
CORE_MODULES  winter, winter-cli, workspace
known         the keys of adjacency
files         for p in paths, in order: files.is_file(p) -> p when Path::extension is "md" and p, compared as given,
              is not collected yet; else walk(p), each not collected yet. No gitignore filter
owner(x)      c := x when files.is_dir(x), else its parent; loop: c/winter-ext.toml is a file -> (name(c), c);
              files.resolve(c) == files.resolve(root), or c has no parent -> ("workspace", root); c := parent of c
name(c)       the manifest's `name` when a non-empty string, else c's final component
requires(c)   owner named "workspace" -> none; else the manifest's `requires` when an array: its non-empty strings
manifest      read raw, once per path: files.read, then str::from_utf8, then config_file::parse(path, bytes);
              absent, unreadable, or an Err of parse -> an empty table. The Rust ExtensionManifest carries no `name`,
              so the raw table is read here
              not UTF-8 -> an empty table and one `fail`, check `extractability`, no file or line, message naming
              rel(manifest) as not UTF-8, after the findings of the file that first read it
              # no file, so no [lint.ignore] rule suppresses it (exemptions.md, Apply)
              registered deviation, decision:reference-crashes: tomllib raises UnicodeDecodeError, the script dies,
              and the run gets one `fail`, check `lint`, carrying the traceback and none of the check's findings
              (extractability.py:173-178, modules/lint/core_lint_service.py:293-315)
per file      (o, R) := owner(file); text unreadable -> skip the file; L := checks::lines(text)
              exempt  := every line of a block, a maximal run of lines whose strip is non-empty, holding a match of
                         MARKER                                                       (extractability.py:84-111)
              per line, numbered from 1: its start stripped of white space begins "```" or "~~~" -> toggle the fence
              and skip; inside a fence -> skip; exempt -> skip
              targets := each REF context, in match order, then each IMPORT module, in match order
              verdict(o, requires(R), t) per target; a finding: source core, check extractability, status fail,
              file rel(file), line its number, the verdict's message and remediation
cycles        after every file finding: one finding per cycle, below
````

```text
# fancy_regex, matched with captures_iter; [\s\x1C-\x1F] is Python's \s; an engine Err ends that line's matches
REF     (?<![A-Za-z0-9_./-])([a-z][a-z0-9-]*):/
        kept when the capture is "workspace" or "winter" or starts "winter-"; matched on the whole line, inline code
        included
IMPORT  (?<![A-Za-z0-9_])@([^\s\x1C-\x1F`]+)
        raw := capture with trailing . , ; : ! ? ) ] } > " ' removed; dropped unless raw holds "/" or "."
        t := files.resolve(parent of file / raw), an absolute raw replacing the parent; t at or under
        files.resolve(R) -> internal, dropped; else owner(t).0 is the target
MARKER  (?i)<!--[\s\x1C-\x1F]*winter-lint:[\s\x1C-\x1F]*example[\s\x1C-\x1F]*-->
```

| Verdict, first that applies | Message                                                           | Remediation                                                                                                                                                         |
| --------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| t == o                      | none                                                              |                                                                                                                                                                     |
| o in CORE_MODULES, t too    | none                                                              |                                                                                                                                                                     |
| o in CORE_MODULES           | ``core module `o` references extension `t` (layering violation)`` | ``A foundation must not depend on an extension. Drop the reference, move the content into core, or mark it `<!-- winter-lint:example -->` if purely illustrative.`` |
| t in CORE_MODULES           | none                                                              |                                                                                                                                                                     |
| t in requires               | none, whether or not t is in known                                |                                                                                                                                                                     |
| t in known                  | `` `o` references `t` but does not declare it in `requires` ``    | ``Add `t` to o's winter-ext.toml `requires`, or mark the reference `<!-- winter-lint:example -->` if it is only an illustration.``                                  |
| otherwise                   | `` `o` references unknown / uninstalled module `t` ``             | ``Declare `t` in `requires` if it is a real dependency, or mark the reference `<!-- winter-lint:example -->` if it is only an illustration.``                       |

```text
# reference: tools/winter-lint/extractability.py:355-432
cycles   depth-first over adjacency's keys in order (bytewise); per node, its requires in declared order, a target
         that is no key skipped; a target on the current path -> cycle := the path from it, then it again; kept
         when its node set is new; an unvisited target -> visited; a finished one -> nothing
finding  source core, check extractability, status fail, no file or line,
         message "dependency cycle in `requires`: " + the cycle joined by " → "  (a self-requirement: "a → a"),
         remediation "Break the cycle — a module's requires graph must be acyclic."
```

### file-size

```text
# reference: modules/lint/core_lint_service.py:60-218; markdown_size.py:27-58
injected    from <root>/AGENTS.md, AGENTS.winter.md, CLAUDE.md, each where files.exists, files.resolve'd, on a stack:
            pop; already seen -> next; mark seen; no file -> next; text unreadable -> next; per line of checks::lines,
            each IMPORT raw (as extractability's, the "/" or "." rule included) -> t := files.resolve(parent / raw);
            push t when not seen and files.is_file(t). No fence, marker, or owner rule applies. The set: all seen
candidates  for p in paths, in order, de-duplicated by files.resolve, first kept:
              files.is_file(p) -> p when Path::extension is "md", unfiltered
              else walk(p), then ignored(p, that list)
measure     per candidate: injected := files.resolve(f) in the set; bytes := files.read(f), unreadable or gone -> skip
            size := effective_bytes(text of bytes); size > threshold, compared as i128 so a negative threshold fails
            every file as Python's integers do -> one finding
threshold   limits.injected_bytes, kind "injected", key injected_bytes when injected; else limits.reference_bytes,
            kind "reference", key reference_bytes (configuration-model.md, core_checks.file_size)
finding     source core, check file-size, status fail, file rel(f), no line
            message      "<rel>: <size> effective bytes (<len(bytes)> raw) exceeds the <kind> threshold of
                         <threshold> effective bytes"
            remediation  "Trim or split this file to bring it under <threshold> effective bytes — whitespace runs and
                         repeated rule characters are already normalized away, so reformatting alone will not move it.
                         Override the threshold in .winter/config.toml under [core_checks.file_size] <key>."
effective   1 each maximal run of white space -> one " "
            2 then each maximal run of four or more equal characters -> three of it, unless char::is_alphanumeric
            3 the UTF-8 length of the result
            # Python's str.isalnum and Rust's is_alphanumeric differ on a few combining marks:
            # decision:functional-parity
```

```text
# product:quality-check-catalog; reference: modules/lint/internal/gitignore_repository.py:18-173
ignored(top, cs)
  cs empty                -> cs, no git call
  every call              git::run(programs, top, …), no -C; Err is exit -1 below
  owner                   git rev-parse --show-toplevel; exit 0, stdout trimmed non-empty, and
                          files.resolve(it) == files.resolve(top) -> filter; else cs whole (a repository above top
                          never filters it) and one Debug record (lint.md, Domain): "<top> is not its own git
                          toplevel; leaving <len(cs)> candidate(s) unfiltered"     (gitignore_repository.py:118)
  batches of 500, in order: git -c core.quotePath=false check-ignore <each path of the batch, absolute>, cwd top
    exit 0 or 1           each non-empty line of stdout, split by checks::lines (made pub(crate)) as str.splitlines splits, is an ignored path; a line starting `"` is
                          unquoted, and one that cannot be is dropped, so its candidate stays, with one Debug record:
                          "could not decode check-ignore output line <repr(line)> in <top>"
                          (gitignore_repository.py:168)
    any other exit, or Err -> the batch stays whole; one Record { level: Warning, origin: "lint",
                          only_when_switched: false }: "git check-ignore failed in <top> (exit <Exit::number, -1 when
                          not started>): <batch length> candidate(s) left unfiltered: <stderr trimmed>"
                          (gitignore_repository.py:153;
                          decision:parallel-workspaces/component-runtime/unswitched-log-records)
  kept                    each candidate whose path bytes equal no ignored path, in order; then one Debug record:
                          "<top>: dropped <len(cs) - len(kept)> of <len(cs)> candidate(s) as gitignored"
                          (gitignore_repository.py:124)
unquote                   "…" with \a \b \t \n \v \f \r \" \\ and one to three octal digits (value & 0xFF) as bytes;
                          shorter than 2, not ending `"`, a final lone "\", or any other escape -> cannot be unquoted
# Python compares U+FFFD-decoded text, so it keeps an ignored file whose name is not UTF-8; bytes compare here:
# decision:functional-parity
```

### required-services

```text
# reference: modules/lint/required_services_check.py:41-279; modules/service/service_catalog_service.py:40-112;
#            modules/lint/core_lint_service.py:327-352
source     files.read(<root>/.winter/config.toml); absent, a directory, or unreadable -> no finding at all
           rel ".winter/config.toml"; config.local.toml and extension manifests are never read
refs       L := checks::lines(text); i := 0; while i < len(L):
             s := L[i] without leading white space; s starts "required_services" and r := the rest without leading
             white space starts "=":
               a := r after "=", without leading white space; j := i
               a holds "[" -> while a holds no "]" and j + 1 < len(L): j += 1; a += " " + L[j]
               refs += each capture of "([^"]*)" in a, then each of '([^']*)' in a, all with line i + 1; i := j + 1
             else i += 1
           # a text scan, not a TOML parse: comments and any table are scanned alike, as the reference does
no refs    -> no finding, and no provider is read
valid      split at the first "/" into two non-empty parts
catalog    services::active(dispatch): Ok(non-empty) as active -> index := services::declared_index(dispatch,
           &mut Diagnostics { err: &mut io::sink(), log: diagnostics.log }, &active, ReadDeclared::Always);
           C := services::catalog(&index)
           # the sink takes declared_index's warning and every line a provider writes, as the reference captured a
           # provider's stderr (core/internal/local_subprocess_runner.py:233)
           then per Err entry of index, in order, one Debug record (lint.md, Domain) through `diagnostics`:
           "catalog: <backend> service provider — <failure>"               (service_catalog_service.py:172-186)
           Ok(empty) or Err (RemovedLayout) -> none, as the reference's failed resolve_all is none
           (core_lint_service.py:333-340)
contains   scope "workspace" -> "workspace/<name>" in C; any other scope -> "*/<name>" in C
names      C, in its order
per ref, in order:
  not valid   fail, file rel, line, message "<rel>: required_services entry <repr(ref)> in 'project' is not a valid
              scope-qualified name. Expected format: 'workspace/<service>' or '<env>/<service>'.", remediation "Use
              'workspace/<service>' for workspace-scoped services or '<env>/<service>' for env-scoped services."
  no catalog  nothing
  not in it   fail, file rel, line, message "<rel>: unknown <workspace-scoped | env-scoped (scope=<repr(scope)>)>
              service <repr(ref)> in 'project'. No provider declares a service named <repr(name)> with scope
              <'workspace' | 'project'>." then " Did you mean: <near, joined ", ">?" when any; remediation "Check the
              service name for typos. Available services: <names joined ", ", or (none)>"
then, no catalog: one warn, file rel, no line
              Ok(empty)     message "required_services references cannot be validated: no service provider is
                            active", remediation "Activate a service provider by creating its configuration file
                            (<the three provider_configs current paths>), or remove the required_services
                            declarations."
              RemovedLayout message "required_services references cannot be validated: " + the error's text, which
                            names the old and the current path, remediation "Move the provider's configuration
                            directory to the current layout, or remove the required_services declarations."
              # the reference names `[capabilities] service`, which decision:builtin-service-providers removed
near(ref)  n := the part after the first "/"; per name c of names, m := its part after the first "/":
           score 1.0 when m == n; 0.8 when either holds the other; else |B(n) ∩ B(m)| / |B(n) ∪ B(m)| over sets of
           character bigrams, 0.0 when the union is empty; stable sort by score, descending; the first three, each
           kept when its score >= 0.1
```

`repr` is `termination::repr`, Python's string `repr`.
