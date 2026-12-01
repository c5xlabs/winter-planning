# Context file

`AGENTS.winter.md` at the workspace root: one row per extension or context-only repository that delivers context, which
the workspace's authored `AGENTS.md` imports. Built by `ws init`'s standalone target, after the exclude file
([activation.md](./activation.md)). The repositories and `adopts` are
[extension-set.md](../../extension-declarations/spec/extension-set.md). How a harness reaches this file is
[context-entry.md](./context-entry.md)'s; the legacy `CLAUDE.winter.md` is never read or written
(`decision:agent-ready-operation/legacy-shim`). Reference locations are paths under `tools/winter-cli/src/winter_cli/`
of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/extensions/context_file.rs — product:declared-contributions,
// engineering:agent-ready-operation/extension-declarations/contribution-provenance
pub(crate) const CONTEXT_FILE: &str = "AGENTS.winter.md";
pub(crate) enum RowKind { Eager, Lazy, Project }
pub(crate) struct Row { pub name: String, pub kind: RowKind, pub text: String }
// false only when the file could not be written; the eager-on-project and manifest-load RepoError events leave it
// true (activation.md, Non-failing RepoError events). The caller ands it into the target's success
pub(crate) fn render(ports: &Ports<'_>, workspace: &Workspace, set: &ExtensionSet, emit: &mut Emit<'_>)
    -> Result<bool, Termination>;
```

## Interfaces

### Rows

```text
# reference: modules/workspace/extension_agentsmd_service.py:120-158,220-335
mode == None                    -> nothing is read or written; true
candidates := extensions, then context_only, each whose source exists
for each r of candidates:
    adopts(mode, r, Context) false  -> no row        # extension-set.md, Adoption: `load = "none"` included
  entry := the first of (r.entry, else index.md, AGENTS.md, context/index.md) that is a file under r.source
    none, r.entry set   -> RepoAction ExtensionWarning, repo r.name, location r.source,
                           detail "no entry point found; tried <candidates joined by ", ">. …"; no row
    none, r.entry unset -> no row, no message
  manifest := the manifest when r.manifest, else none; a load failure -> RepoError repo r.name, not failing, and none:
              the row renders under its repository kind's defaults           # extension-manifest.md, Failure handling
  project := r.source is under <root>/projects                   # path-based: a standalone placed there is a project
  load := r.load, else manifest.load, else Lazy when project, else Eager
  project and load == Eager -> RepoError repo r.name, not failing ("load = \"eager\" is not available to a project-repo
                             extension");
                               load := Lazy
  project                    -> Project row
  r.source not under root    -> no row, no message
  load == Lazy               -> Lazy row; else Eager row
```

| Row       | Text                                                                                |
| --------- | ----------------------------------------------------------------------------------- |
| `Eager`   | `- **<name>**: @<relative>/<entry>`                                                 |
| `Lazy`    | `- **[<name>](<relative>/<entry>)**`, then " — " and the description when set       |
| `Project` | `` - **<name>**: `<env>/<name>/<entry>` ``, then " — " and the description when set |

`<relative>` is the source relative to the root with `/` separators; `<description>` is the manifest's `description`.

### File

```text
# product:harness-context-entry, product:declared-contributions
content := "# Path notation resolution", ""
           Eager rows, sorted by name
           "" when Eager rows exist and Lazy rows exist; Lazy rows, sorted by name
           "" when Eager or Lazy rows exist and Project rows exist
           "`<env>` below binds to the feature-env directory you are working in; from the workspace root, where no env
            is bound, read the source checkout at `projects/<name>/` instead.", ""     # only when Project rows exist
           Project rows, sorted by name
           joined by "\n", then a final "\n"
no row at all  -> the file is left as it was, no event; true
                  # registered deviation, decision:agent-ready-operation/extension-management/context-file-retention:
                  # the reference deletes it and reports agents_winter_removed
content equal to the file  -> no write, no event
otherwise  -> one update of the file through the file port; RepoAction AgentsWinterUpdated, detail every rendered
              name sorted, joined by ", "
an io::Error, or an existing file that is not UTF-8 -> RepoError repo "winter-extensions", "AGENTS.winter.md —
              <cause>", no write; false   # not UTF-8: registered deviation, decision:reference-crashes; the
              reference stops the run with an uncaught error
```
