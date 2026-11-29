# Extension set

Which declared repositories act as extensions, where each one's contributions come from, and which contribution kinds
each consumer takes from it under `adopt_extensions`. Every extension consumer resolves from one configuration snapshot
through `resolve`, and the membership tests that delivered specs already hold are re-expressed over it (Domain). The
repository entries and `adopt_extensions` are those of the
[configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md); a
standalone's location is `standalone_location` of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md). Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/extensions.rs — engineering:contribution-provenance, product:extension-inventory
pub enum ExtensionKind { Standalone, Project }
pub enum Membership { Adopted, ContextOnly, OptedOut }

// One declared repository, resolved for extension consumers.
pub struct Extension {
    pub name: String,
    pub kind: ExtensionKind,          // Standalone also for a repository declared as both kinds
    pub membership: Membership,       // Membership, below
    pub manifest: bool,               // <source>/winter-ext.toml is a file, when resolve ran
    pub source: PathBuf,              // the checkout contributions are read from; never a feature worktree
    pub prefix: Option<String>,       // the standalone entry's `prefix`, kept as written; None for a project
    pub load: Option<LoadMode>,
    pub entry: Option<Vec<String>>,
    pub config_dir: PathBuf,          // absolute and resolved; WINTER_EXT_CONFIG_DIR of the invocation contract
}

pub struct ExtensionSet {
    pub extensions: Vec<Extension>,   // Adopted: standalones not opted out, in merged order, then project extensions
    pub context_only: Vec<Extension>, // ContextOnly: manifest-less projects that ask for context
    pub opted_out: Vec<Extension>,    // OptedOut: `extension = false`, standalones then projects
}

// Reads the configuration and, for each declared repository, whether winter-ext.toml is a file under its source:
// one is_file per repository, no manifest parse, no git. Not pure: its answer changes when a checkout appears. `ws init`
// runs it after the projects target, then again after the standalone fan-out, and refreshes a standalone's `manifest`
// on its worker after its checkout, so a fresh clone is seen (activation.md). Every other command runs it once.
pub fn resolve(files: &dyn ReadFiles, workspace: &Workspace) -> ExtensionSet;
pub fn refresh_manifest(files: &dyn ReadFiles, extension: &mut Extension);

// The one adoption gate, from the extension's own membership, manifest flag, and entry.
pub enum Contribution { Skills, Agents, ExcludeGlobs, Retraction, Context, Hooks, Doctor, Lint, Requires }
pub fn adopts(mode: AdoptExtensions, extension: &Extension, contribution: Contribution) -> bool;
```

`bootstrap::extension`, `bootstrap::eligible`, and the standalone target's `active` test of reconciliation.md, and the
eligible names of prune.md, are re-expressed over `resolve`: `active` is "any standalone, or any project in one of the
three lists", and `eligible` is the existing standalones, then the `Project` members of `extensions`. Their observable
results are unchanged.

## Data

### Membership

```text
# reference: modules/workspace/repository_factory.py:113-287
standalone entry S                        source       standalone_location(root, S.name, S.path)
                                          config_dir   resolve(root / (S.config_dir, else ".winter/config/<name>"))
  P := the project entry of the same name, when there is one
  extension  := S.extension and (P absent or P.extension)       # false on either entry opts the repository out
  load       := S.load, else P.load                             # the project entry fills what S leaves unset
  entry      := S.entry, else P.entry
  -> extensions when extension, else opted_out                  # whatever the mode and whatever is on disk

project entry P, no standalone of its name
                                          source       <root>/projects/<name>, the source checkout
                                          config_dir   resolve(root / ".winter/config/<name>")
  P.extension false                                      -> opted_out
  <source>/winter-ext.toml a file                         -> extensions
  P.load is "none", or neither P.load nor P.entry set     -> in no list
  otherwise                                               -> context_only
# a `nested` project has extension false (configuration model), so it is opted_out: inside the child workspace its
# own projects are resolved by that workspace's own run
```

An opted-out repository stays in every repository operation (clone, fetch, pull, pins, status); only the extension
consumers below read this set. A double declaration is one extension, read from the standalone entry, without a message
(`repository_factory.py:236-261`); dropping the standalone entry makes the project entry's resolution apply on the next
snapshot. `ws status --json`'s `workspace.extensions` is the names of the standalones in `extensions`, in merged order,
as [status.md](../../../../delivered/parallel-workspaces/coordinated-git/spec/status.md) gives it.

### Adoption

`adopts(mode, e, contribution)`; `m` is `e.manifest`, and "entry asks" is `e.load` or `e.entry` set:

| Contribution              | Membership     | `none` | `winter`                                   | `all`               | Reference                                                                                                                                |
| ------------------------- | -------------- | ------ | ------------------------------------------ | ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `Skills`, `Agents`        | `Adopted`      | no     | `m`                                        | yes                 | `modules/workspace/extension_symlink_service.py:61-70`, `agent_install.py:71-80`                                                         |
| `Retraction`              | `OptedOut`     | no     | `m`                                        | yes                 | `modules/workspace/extension_symlink_service.py:113-122`, `agent_install.py:177-183`                                                     |
| `ExcludeGlobs`            | `Adopted`      | no     | `m`                                        | yes                 | `modules/workspace/extension_exclude_service.py:199-205`                                                                                 |
| `Context`                 | not `OptedOut` | no     | `e.load` not `none`, and entry asks or `m` | `e.load` not `none` | `modules/workspace/extension_agentsmd_service.py:120,220-233`                                                                            |
| `Hooks`, `Doctor`, `Lint` | `Adopted`      | no     | `m`                                        | `m`                 | `modules/workspace/extension_hook_service.py:133-147`, `doctor/extension_probe_service.py:43-50`, `lint/extension_lint_service.py:48-58` |
| `Requires`                | `Adopted`      | `m`    | `m`                                        | `m`                 | `modules/graph/graph_service.py:36-48`; decision:agent-ready-operation/extension-management/adoption-policy                              |

Any other membership answers no. A `ContextOnly` member always has entry asks.

A manifest-less standalone under `all` loads as an empty manifest for the first three rows; nothing executable runs from
it. `load = "none"` on the entry withholds the context row alone. Workspace skills are not an extension and are
projected under every mode (`epic:agent-ready-operation/harness-projection`).

### Consumers

| Consumer                                                                                                                            | Reads                                                                                                                                         | Reference                                                                                     |
| ----------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `ws init` activation ([activation.md](./activation.md))                                                                             | `extensions`, `context_only`, `opted_out`                                                                                                     | `modules/workspace/init_service.py:139-221`                                                   |
| Hook dispatch ([lifecycle-hooks.md](../../executable-extensions/spec/lifecycle-hooks.md)): `ws init`, `ws init <env>`, `ws destroy` | `extensions` whose source exists                                                                                                              | `init_service.py:286-292,338-346`, `destroy_service.py:263-268`                               |
| `winter doctor`, `winter lint`, `winter agents`                                                                                     | `extensions`                                                                                                                                  | `doctor/doctor_service.py:84`, `lint/lint_service.py:50`, `agents/agent_matrix_service.py:64` |
| Dependency graph                                                                                                                    | `extensions`                                                                                                                                  | `graph/graph_service.py:38`                                                                   |
| `ws prune`                                                                                                                          | its eligible names and exclude refresh, as [prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md) gives them | `modules/workspace/prune_service.py:84-100`                                                   |
| `ws status`                                                                                                                         | the standalones of `extensions`                                                                                                               | `modules/workspace/workspace_snapshot_service.py:323-324`                                     |
