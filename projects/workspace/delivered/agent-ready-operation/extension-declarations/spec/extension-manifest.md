# Extension manifest

The `winter-ext.toml` file an extension repository declares itself with: every key, its default, its validation, and
what a failure does. The format is the reference tool's without its provider and provision keys
(`decision:agent-ready-operation/extension-declarations/manifest-policy`). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`; the manifest reader is
`modules/workspace/extension_manifest.py:292-400`. How the declared programs are run is the
[invocation contract](../../../../work/agent-ready-operation/executable-extensions/spec/invocation-contract.md).

The manifest is a contract toward extension authors: the keys, what is accepted, and what is refused are fixed. The
wording of a refusal is the binary's own (`decision:functional-parity`); the reference texts are in the files cited per
section.

## System

```text
location:   <checkout root>/winter-ext.toml
            checkout root = a standalone repository's clone directory, or a project repository's source checkout
candidates: the extensions and opted-out repositories of extension-set.md, filtered per contribution by
            `adopts` there   # decision:agent-ready-operation/extension-declarations/adoption-policy
absent:     under `winter`, nothing unless the workspace entry sets `load` or `entry`, and then context only;
            under `all`, a standalone gets context at its default load, and skills, agents, and exclude globs
            from the default directories, as an empty manifest would; a project repository is an
            extension only with a manifest, so under either mode it gets context only, when its entry
            sets `load` or `entry`; retraction loads an opted-out repository's absent manifest under `all` as an
            empty one (extension-set.md, Adoption)  # reference: modules/workspace/repository_factory.py:183-185,229-233
gone:       `present` true and no file there when `load` reads it fails as `File`, as the reference's read of a
            missing path does  # reference: modules/workspace/extension_manifest.py:310-315
```

## Domain

```rust
// crates/core/src/extensions/manifest.rs — product:extension-inventory
// The manifest as every reader sees it. `present` false loads as an empty manifest: the defaults below.
pub struct ExtensionManifest {
    pub prefix: String,                           // Prefix resolution
    pub skills_dir: Option<Result<String, ConfigValue>>, // as declared, not type-checked: Ok the string, Err a
                                                  // value of another type, which fails only the readers that use
                                                  // it (Top-level keys); None: "skills", then ".claude/skills"
    pub agents_dir: Option<Result<String, ConfigValue>>, // None: "agents", then ".claude/agents"
    pub hooks: Vec<(String, String)>,             // [hooks] string values, "" included, in file order
    pub doctor: Option<String>,                   // a non-empty string, else None
    pub lint: Vec<String>,                        // the non-empty string scripts; [lint.ignore] is read by its owner
    pub requires: Vec<String>,
    pub description: Option<String>,              // a non-empty string, else None
    pub load: Option<LoadMode>,                   // Eager or Lazy
    pub exclude_paths: Vec<String>,               // normalised, de-duplicated
    pub exclude_space_kinds: Vec<String>,
}
pub fn load(files: &dyn ReadFiles, extension: &Extension, present: bool) -> Result<ExtensionManifest, ManifestError>;
// a pure read: no write, no child process, no cache across calls, so each reader sees the file as it is now
```

```rust
// engineering:typed-outcomes, engineering:manifest-validation
// Every way reading one winter-ext.toml fails. A reader that reports it emits a RepoError whose message is
// RepoMessage::Manifest(ManifestError), a variant crates/core/src/termination.rs gains; an excludes declaration
// failure is matched as Manifest(ManifestError::ExcludesDeclaration(_)), so it keeps its own kind
// (results-and-exit-codes.md, RepoMessage). Hook dispatch carries it as Hook(HookError::Manifest) instead
// (lifecycle-hooks.md).
#[derive(Debug, Clone, PartialEq, Eq, thiserror::Error)]
pub enum ManifestError {
    File { cause: String },             // exists but cannot be read, or is not valid TOML: the FileCause
                                        // rendered, as RepoMessage's other causes are, so RepoMessage keeps
                                        // Clone and Eq
    Load { value: ConfigValue },
    HooksNotTable { found: ValueType }, // registered deviation: the reference tool crashes; falsy values are no hooks
    SourceDirEscape { key: SourceDirKey, value: String }, // registered deviation: unchecked in the reference
    PrefixInvalid { value: ConfigValue },                  // registered deviation: unchecked in the reference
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
pub enum ExcludesKey { Paths, SpaceKinds }
```

`FileCause`, `ConfigValue`, and `ValueType` are defined in the
[configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md);
results-and-exit-codes.md is the
[component runtime's](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).

## Data

### Top-level keys

| Key           | Type                              | Default                         | Rule                                                                                                                                                                                                                                                                                                                                                                                                                            |
| ------------- | --------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`        | string                            | the repository's catalog name   | Read only as a step of Prefix resolution.                                                                                                                                                                                                                                                                                                                                                                                       |
| `prefix`      | string                            | see Prefix resolution           | A resolved prefix that is not a string, is empty, `.`, `..`, or contains `/` or `\` fails the manifest (registered deviation).                                                                                                                                                                                                                                                                                                  |
| `description` | string                            | unset                           |                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `load`        | `eager` \| `lazy`                 | undeclared                      | Absent or `""` is undeclared. Any other value fails the manifest. `none` is valid only in the workspace entry.                                                                                                                                                                                                                                                                                                                  |
| `skills_dir`  | string                            | `skills`, then `.claude/skills` | When set, replaces both defaults. Not type-checked: the manifest loads, and a non-string fails each reader that joins it as a path, as harness-projection's passes and drift inspection and agent-model-resolution's walk state; the readers that do not use it are unaffected, as in the reference. A string that is absolute, has a `..` segment, or resolves outside the checkout fails the manifest (registered deviation). |
| `agents_dir`  | string                            | `agents`, then `.claude/agents` | Same.                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `doctor`      | non-empty string, repo-relative   | unset                           | Checked when the probe runs. Not a string, or empty, is unset, without a message.                                                                                                                                                                                                                                                                                                                                               |
| `lint`        | string, array of string, or table | `[]`                            | Scalar or array = script paths. Table reads `lint.scripts`, `lint.ignore.paths`, `lint.ignore.checks`. Only non-empty string items are kept; any other shape is `[]`, without a message (`extension_manifest.py:146-156,336`).                                                                                                                                                                                                  |
| `requires`    | array of string                   | `[]`                            | Not an array → `[]`; non-string and empty items dropped.                                                                                                                                                                                                                                                                                                                                                                        |

### Tables

| Table        | Keys                                                      | Rule                                                                                                                                                                                                                                     |
| ------------ | --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `[hooks]`    | `on_env_init`, `on_env_destroy`, `on_workspace_reconcile` | Repo-relative script paths. Other string keys are kept and never run; non-string values are dropped. A falsy non-table is no hooks. A hook runs only when declared and non-empty: `""` is not run (`extension_hook_service.py:194-196`). |
| `[excludes]` | `paths`, `space_kinds`                                    | Closed. Rules below. A malformed table fails the whole manifest, as an excludes declaration failure.                                                                                                                                     |

### Prefix resolution

```text
# reference: modules/workspace/extension_manifest.py:318; modules/workspace/repository_factory.py:112-120,309-336
first that is non-empty: workspace entry `prefix`  >  manifest `prefix`  >  manifest `name`  >  catalog name
                # non-empty is Python truth: "", 0, 0.0, false, and an empty array or table fall through, and a workspace
                # `prefix = ""` is kept as written and falls through (config/workspace.py:201)
                # a manifest value that is non-empty and not a string fails as PrefixInvalid (registered deviation:
                # the reference uses the value as is, so its artifacts would be named by Python's rendering of it)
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

The first broken rule fails the table, checked in this order: not a table; fields other than the two, listed sorted;
`paths`, then `space_kinds`, not an array; each path in order, empty or not a string first, then the six path rules in
the order `ExcludesPathFault` lists them; each space kind in order. A path names the root alone when every `/`-separated
segment after one leading `/` is empty or `.`. `space_kinds` is de-duplicated in order, as `paths` is. Absent,
`[excludes]` declares nothing. Reference: `modules/workspace/extension_manifest.py:75-133`.

## Flows

### Failure handling

```text
# engineering:manifest-validation, decision:agent-ready-operation/extension-declarations/manifest-policy
# reference: modules/workspace/extension_manifest.py:310-381
unknown top-level key, unknown key in [hooks]    -> ignored, no message
any ManifestError                                -> the manifest load fails: a repo error whose cause is the error
first failure wins, in this order: File, PrefixInvalid, SourceDirEscape (skills_dir, then agents_dir), HooksNotTable,
RemovedKey, Load, ExcludesDeclaration
```

Each reader of a manifest decides what a failed load does. The table is informative: each row is the owning epic's
contract, stated in its own spec, and is built there:

| Reader                                                                                                                         | On a failed manifest load                                                                                                                                             | Reference                                                                                                                                                                                                                                                                         |
| ------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The skill pass and the agent pass                                                                                              | A RepoError for that extension; the pass writes and prunes nothing.                                                                                                   | `modules/workspace/extension_symlink_service.py:71-100`, `agent_install.py:82-162`                                                                                                                                                                                                |
| Exclude lines                                                                                                                  | A RepoError; the block keeps its path line alone. Only an `ExcludesDeclaration` fails the run ([exclude-lines.md](../../extension-management/spec/exclude-lines.md)). | `modules/workspace/extension_exclude_service.py:206-218`                                                                                                                                                                                                                          |
| Context file                                                                                                                   | A RepoError that does not fail the run; the row renders under its repository kind's defaults ([context-file.md](../../extension-management/spec/context-file.md)).    | `modules/workspace/extension_agentsmd_service.py:333-347`                                                                                                                                                                                                                         |
| Hook dispatch                                                                                                                  | That repository's hook fails with the repo error; see the invocation contract.                                                                                        | `modules/workspace/extension_hook_service.py:186-200`                                                                                                                                                                                                                             |
| `winter doctor`'s extension probe, `winter lint`                                                                               | One failing result named `manifest` carrying the error, for that extension.                                                                                           | `modules/doctor/extension_probe_service.py:53-65`, `modules/lint/extension_lint_service.py:60-68`                                                                                                                                                                                 |
| Dependency graph                                                                                                               | As `epic:agent-ready-operation/dependency-graph` states; the reference leaves the extension out and logs the cause at warning level.                                  | `modules/graph/graph_service.py:41-46`                                                                                                                                                                                                                                            |
| Silent readers: retraction and its prefix lookup, `winter agents`, the doctor agent and skill probes, the agent override check | That extension is skipped without a user-visible message; the run continues.                                                                                          | `modules/workspace/agent_install.py:195`, `modules/workspace/extension_symlink_service.py:118-124`, `modules/workspace/agent_transform/agent_enumerator.py:114`, `modules/workspace/agent_transform/agent_copy_inspector.py:108`, `modules/doctor/skill_probe_service.py:251-253` |
| Any other reader                                                                                                               | The repo error propagates to that reader's caller; the owning command's spec states the result.                                                                       |                                                                                                                                                                                                                                                                                   |

The workspace configuration's own `[provision]` table and its faults are
[provision-declarations.md](../../../../delivered/running-environments/resource-provisioning/spec/provision-declarations.md)
of `epic:running-environments/resource-provisioning`.
