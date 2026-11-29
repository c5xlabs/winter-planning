# Extension manifest

The `winter-ext.toml` file an extension repository declares itself with: every key, its default, its validation, and
what a failure does. The format is the reference tool's without its provider and provision keys
(`decision:agent-ready-operation/extension-management/manifest-policy`). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`; the manifest reader is
`modules/workspace/extension_manifest.py:292-400`. How the declared programs are run is the
[invocation contract](../../executable-extensions/spec/invocation-contract.md).

The manifest is a contract toward extension authors: the keys, what is accepted, and what is refused are fixed. The
wording of a refusal is the binary's own (`decision:functional-parity`); the reference texts are in the files cited per
section.

## System

```text
location:   <checkout root>/winter-ext.toml
            checkout root = a standalone repository's clone directory, or a project repository's source checkout
candidates: every declared repository whose workspace entry does not set `extension = false`,
            filtered by the workspace key `adopt_extensions` (none | winter | all)
            # decision:agent-ready-operation/extension-management/adoption-policy
absent:     under `winter`, nothing unless the workspace entry sets `load` or `entry`, and then context only;
            under `all`, a standalone gets context at its default load, and skills, agents, and exclude globs
            from the default directories, as an empty manifest would; a project repository is an
            extension only with a manifest, so under either mode it gets context only, when its entry
            sets `load` or `entry`  # reference: modules/workspace/repository_factory.py:183-185,229-233
```

Default entry point, when the workspace entry names none (a manifest has no `entry` key): the first that exists of
`index.md`, `AGENTS.md`, `context/index.md`.

## Domain

```rust
// engineering:typed-outcomes, engineering:manifest-validation
// Every way reading one winter-ext.toml fails. Carried as the typed cause of a RepoError;
// ExcludesDeclaration keeps its own kind so callers can match it.
#[derive(Debug, thiserror::Error)]
pub enum ManifestError {
    File(FileCause),                    // exists but cannot be read, or is not valid TOML
        Load { value: ConfigValue },
    HooksNotTable { found: ValueType }, // registered deviation: the reference tool crashes; falsy values are no hooks
    SourceDirEscape { key: SourceDirKey, value: String }, // registered deviation: unchecked in the reference
    PrefixInvalid { value: String },                       // registered deviation: unchecked in the reference
    RemovedKey { key: RemovedManifestKey },
    ExcludesDeclaration(ExcludesFault),
}

// decision:builtin-service-providers, decision:workspace-provision-handlers;
// registered deviation: the reference reads each of these
pub enum RemovedManifestKey { Provides, Implements, OrchestrateServices, Service, Provision }

pub enum SourceDirKey { SkillsDir, AgentsDir }

pub enum ExcludesFault {
    NotTable { found: ValueType },
    UnknownFields { fields: Vec<String> },
    NotStringList { key: ExcludesKey, found: ValueType },
    PathEmpty { value: ConfigValue },
    Path { value: String, fault: ExcludesPathFault },
    SpaceKind { value: ConfigValue },
}
pub enum ExcludesPathFault { ControlCharacter, Negated, Comment, HomeDriveOrUnc, ParentSegment, RootOnly }
```

`FileCause`, `ConfigValue`, and `ValueType` are defined in the
[configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md).

## Data

### Top-level keys

| Key           | Type                              | Default                         | Rule                                                                                                                                                       |
| ------------- | --------------------------------- | ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`        | string                            | the repository's catalog name   | Read only as a step of Prefix resolution.                                                                                                                  |
| `prefix`      | string                            | see Prefix resolution           | A resolved prefix that is empty, `.`, `..`, or contains `/` or `\` fails the manifest (registered deviation).                                              |
| `description` | string                            | unset                           |                                                                                                                                                            |
| `load`        | `eager` \| `lazy`                 | undeclared                      | Absent or `""` is undeclared. Any other value fails the manifest. `none` is valid only in the workspace entry.                                             |
| `skills_dir`  | string                            | `skills`, then `.claude/skills` | When set, replaces both defaults. Not type-checked. Absolute, a `..` segment, or resolving outside the checkout fails the manifest (registered deviation). |
| `agents_dir`  | string                            | `agents`, then `.claude/agents` | Same.                                                                                                                                                      |
| `doctor`      | non-empty string, repo-relative   | unset                           | Checked when the probe runs.                                                                                                                               |
| `lint`        | string, array of string, or table | `[]`                            | Scalar or array = script paths. Table reads `lint.scripts`, `lint.ignore.paths`, `lint.ignore.checks`.                                                     |
| `requires`    | array of string                   | `[]`                            | Not an array → `[]`; non-string and empty items dropped.                                                                                                   |

### Tables

| Table        | Keys                                                      | Rule                                                                                                                                |
| ------------ | --------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `[hooks]`    | `on_env_init`, `on_env_destroy`, `on_workspace_reconcile` | Repo-relative script paths. Other string keys are kept and never run; non-string values are dropped. A falsy non-table is no hooks. |
| `[excludes]` | `paths`, `space_kinds`                                    | Closed. Rules below. A malformed table fails the whole manifest, as an excludes declaration failure.                                |

### Prefix resolution

```text
# reference: modules/workspace/extension_manifest.py:318; modules/workspace/repository_factory.py:112-120,309-336
first that is set: workspace entry `prefix`  >  manifest `prefix`  >  manifest `name`  >  catalog name
catalog name  = the repository entry's declared `name`, else the name derived from its `url`
                it is not the directory the repository is checked out in: a standalone entry with `path` set is
                checked out under <root>/<path> and still falls back to its catalog name
overlap(a, b) = a == b, or one starts with the other followed by "-"
```

### Removed keys

`[provides]`, `[implements]`, `orchestrate_services`, and `[[service]]` declared providers and contributed service
definitions, which `decision:builtin-service-providers` removes. Any of them present, whatever its value, fails the
manifest as `RemovedKey`, the first found in that order; the message says that service providers are built in and that
the extension's repository entry can be removed. This is a registered deviation: the reference tool reads all four.

`[provision]` declared dependency, resource, and data handlers, which `decision:workspace-provision-handlers` removes.
Present, whatever its value, it fails the manifest as `RemovedKey` after the four above; the message says that
provisioning is declared in the workspace configuration's `[provision]` table. This is a registered deviation: the
reference tool collects these handlers after the workspace's own.

### `[excludes]`

| Field         | Type            | Rule                                                                                                                                                                                                                    |
| ------------- | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `paths`       | array of string | Each non-empty; no newline, carriage return, or NUL; no leading `!` or `#`; no leading `~`, backslash, drive prefix, or `//`; no `..` segment; not the root alone. Normalised to a leading `/`; de-duplicated in order. |
| `space_kinds` | array of string | Each matches `^[A-Za-z0-9][A-Za-z0-9._-]*$`.                                                                                                                                                                            |

Each broken rule is one `ExcludesFault` (`modules/workspace/extension_manifest.py:34-290`): the table is not a table; it
holds a field other than the two; a field is not an array of strings; a path is empty or not a string; a path breaks one
of the six path rules; a space kind does not match.

## Flows

### Failure handling

```text
# engineering:manifest-validation, decision:agent-ready-operation/extension-management/manifest-policy
# reference: modules/workspace/extension_manifest.py:360-381
unknown top-level key, unknown key in [hooks]                               -> ignored, no message
file unreadable, TOML parse failure, invalid `load`, a removed key,
a truthy [hooks] that is not a table, an escaping source dir, an invalid prefix,
malformed [excludes]                         -> the manifest load fails: a repo error
                                                                               whose cause is the ManifestError
```

Each reader of a manifest decides what a failed load does:

| Reader                                                                                               | On a failed manifest load                                                                                                                                                            | Reference                                                                                                                                                                                                                                                                 |
| ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Context generation                                                                                   | The load error is reported and the repository falls back to its repo-kind context defaults, an excludes declaration failure included; the run still fails through the excludes step. | `modules/workspace/extension_manifest.py:34`                                                                                                                                                                                                                              |
| Hook dispatch                                                                                        | That repository's hook fails with the repo error; see the invocation contract.                                                                                                       | `modules/workspace/extension_hook_service.py`                                                                                                                                                                                                                             |
| Silent readers: retraction and its prefix lookup, `winter agents`, the doctor agent and skill probes | That extension is skipped without a user-visible message; the run continues.                                                                                                         | `modules/workspace/agent_install.py:195`, `modules/workspace/extension_symlink_service.py:123`, `modules/workspace/agent_transform/agent_enumerator.py:114`, `modules/workspace/agent_transform/agent_copy_inspector.py:108`, `modules/doctor/skill_probe_service.py:242` |
| Any other reader                                                                                     | The repo error propagates to that reader's caller; the owning command's spec states the result.                                                                                      |                                                                                                                                                                                                                                                                           |

The workspace configuration's own `[provision]` table and its faults are
[provision-declarations.md](../../../running-environments/resource-provisioning/spec/provision-declarations.md) of
`epic:running-environments/resource-provisioning`.

### Exclude block extension lines

The `extra` lines that
[managed-content.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md) places after
an eligible block's path line:

```text
# reference: modules/workspace/extension_exclude_service.py:125-143,199-249
eligible       every present standalone, and every present project extension, whose path is under the root
globs          .claude/skills/<p>-*, .claude/skills/<p>, .codex/skills/<p>-*, .codex/skills/<p>,
               .opencode/skill/<p>-*, .opencode/skill/<p>, .claude/agents/<p>-*, .codex/agents/<p>-*,
               .opencode/agent/<p>-*            # p = the resolved prefix; agents have no bare-prefix line
extra          globs, then the declared rules: [excludes] paths, then one anchored, escaped directory rule per
               space kind, de-duplicated in order
no globs, no rules   `extension = false`; no manifest under `winter`; the manifest load fails (reported; an
               excludes declaration failure also fails the run)
globs, no rules      a space kind resolves to the workspace root (reported; the run fails)
skipped rule         a space kind that resolves outside the workspace, without a message
```

### Generated context file

`AGENTS.winter.md` at the workspace root, rendered from every present extension and context-only repository:

```text
# reference: modules/workspace/extension_agentsmd_service.py:120-199,280-335
adopt_extensions = none   nothing is read or written
row source     the first existing entry candidate; none found -> no row, and an `extension_warning` naming the
               candidates when the entry was set explicitly
load           workspace entry, else manifest, else eager for a standalone and lazy for a project repository;
               `eager` on a project repository is a repo error (the run fails) and renders lazily
eager row      - **<name>**: @<relative>/<entry>
lazy row       - **[<name>](<relative>/<entry>)**, then " — <description>" when the manifest has one
project row    - **<name>**: `<env>/<name>/<entry>`, then " — <description>" when the manifest has one
skipped        a standalone outside the workspace root, without a message
file           "# Path notation resolution", a blank line, eager rows, lazy rows, then the project rows after the
               line "`<env>` below binds to the feature-env directory you are working in; from the workspace root,
               where no env is bound, read the source checkout at `projects/<name>/` instead." and a blank line;
               each group sorted by name and separated from the one before by a blank line; a final newline
no rows        the file is left as it was; registered deviation, context-file-retention: the reference deletes
               it, reported as `agents_winter_removed`
```

## Open questions

- `skills_dir` and `agents_dir` are not type-checked by the reference tool, so a non-string value fails later, where the
  directory is used. Engineering pins the observable result with a recorded scenario in
  `epic:agent-ready-operation/harness-projection`.
