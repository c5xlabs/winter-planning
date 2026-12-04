# Exclude lines

The `extra` lines of an eligible block of the workspace exclude file: what follows the path line that
[managed-content.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md), The
workspace exclude file, writes. The eligible set, its order, and the path line are `eligible` of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), standalone
target, and `ws prune`'s `reaggregate` builds the same lines (`ws prune`, below). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/extensions/exclude_lines.rs — product:extension-assets, engineering:exclude-authority
// The extra lines of one eligible repository, and whether its declarations held. false fails the run: the caller
// ands it into the target's success. A RepoError event, repo the repository's name, precedes every false and every
// dropped declaration below; the one RepoError that leaves true is listed in activation.md, Non-failing RepoError
// events. Re-exported by name from lib.rs, as are space_dir and Homes, so each is reachable from the change that adds
// it: no lint attribute covers code nothing calls (context/standards/rust.md, Lint attributes).
pub fn extra(ports: &Ports<'_>, workspace: &Workspace, homes: &Homes, repository: &Extension,
    emit: &mut Emit<'_>) -> Result<(Vec<String>, bool), Termination>;

// crates/core/src/config_model — the [space] table of configuration-model.md, which the delivered code already loads.
// Pure: computes a path and creates nothing. artifact-space's `winter space` reuses it.
pub fn space_dir(space: &Space, root: &Path, homes: &Homes, kind: &str) -> PathBuf;

// crates/core/src/process.rs — the home directories a leading "~" names, as Python's expanduser reads them. The
// library reads no environment or password database: the binary builds this once, as it snapshots the environment,
// and hands it to the run in Invocation, whose Context passes it to the commands; a test builds its own.
pub struct Homes {
    pub own: Option<PathBuf>,              // std::env::home_dir(): HOME, then the password database
    pub user: fn(&str) -> Option<PathBuf>, // the named user's home from the password database; None when unknown
}
// The binary's `user` reads the password database through libc's getpwnam_r, the libc the binary already links; its
// unsafe block sits in crates/cli/src/main.rs, which joins the files context/standards/rust.md names as holding
// unsafe, with the comment stating why the block is sound.
```

`extra` runs only once `finalize` has located the exclude file for writing and written its `winter-config` block, and
only when the mode is not `none`: a root that is not a git repository, or whose exclude file cannot be located, reads no
manifest and reports nothing from this step (`modules/workspace/extension_exclude_service.py:85-121`). The delivered
`finalize` and `reaggregate` change for it:

```rust
// crates/core/src/workspace_exclude.rs — Eligible loses `extra`; the lines come from the callback
pub type Extra<'a> = dyn FnMut(&Eligible) -> Result<(Vec<String>, bool), Termination> + 'a;
pub fn finalize(ports: &Ports<'_>, root: &Path, mode: AdoptExtensions, eligible: &[Eligible], extra: &mut Extra<'_>,
    keep: &[String]) -> Result<Result<(Finalized, bool), GitFailure>, Termination>;
// crates/core/src/prune.rs
// set: the one the survey resolved, which extension-set.md has ws prune resolve once and reaggregate read
pub fn reaggregate(ports: &Ports<'_>, workspace: &Workspace, set: &ExtensionSet, homes: &Homes,
    retained_blocks: &[String], emit: &mut Emit<'_>) -> Result<Result<(Finalized, bool), GitFailure>, Termination>;
```

`finalize` writes the `winter-config` block by its own update once the file is located, as the reference does
(`extension_exclude_service.py:97-111`); under any mode but `none` it then calls `extra` per eligible repository, in
order, and writes the extension blocks by a second update (`:148-158`). The `bool` is the and of every `extra`'s; under
`none`, or with no repository, it is true. The `ws init` caller passes a callback over `extra(…)` below; until this
epic's exclude lines land, a callback returning `([], true)` keeps today's blocks.

## Interfaces

```text
# reference: modules/workspace/extension_exclude_service.py:117-143,175-249

globs(p)  .claude/skills/<p>-*  .claude/skills/<p>  .codex/skills/<p>-*  .codex/skills/<p>
          .opencode/skill/<p>-*  .opencode/skill/<p>  .claude/agents/<p>-*  .codex/agents/<p>-*  .opencode/agent/<p>-*
          # in this order; agent directories have no bare-prefix line

extra(r)
  adopts(mode, r, ExcludeGlobs) false                       -> [], true          # the path line alone; opted out too
  the manifest load fails with ExcludesDeclaration          -> RepoError, [], false
  the manifest load fails otherwise                         -> RepoError, not failing, [], true   # activation.md
  rules := [excludes] paths, then rule(kind) for each space kind, skipping None; de-duplicated, first kept
  a space kind resolves to the workspace root               -> RepoError, globs(prefix), false   # no rule is kept
  -> globs(prefix) then rules, true

space_dir(kind)                                             # reference: config/models.py:917-941
  at(v, base) := v with a leading "~" expanded to homes.own -> that, when absolute; v absolute -> v; else base/v
  -> at(space.kinds[kind], else kind, at(space.root, root))
  "~user…"                                                 -> (homes.user)(user), the password database, as
                                                            Python's expanduser
  an unknown user, or own None and a lone leading "~"      -> v kept as written, then read as relative
                                                            # registered deviation, decision:reference-crashes: the
                                                            # reference's expanduser raises (config/models.py:938)

rule(kind)
  d := normalize(space_dir(kind)), r := normalize(root)     # lexical: "." and ".." folded, no link resolution
  d == r                                                    -> the error above
  d not under r                                             -> None, no message
  -> "/" + each component of d relative to r, escaped, joined by "/" + "/"
escaped(component)  "\" before each of \ * ? [ ]; then a trailing space becomes "\ "   # extension_exclude_service.py:30-36
```

Looking up a space kind creates no directory. Personal overlays under `.winter/config/` are kept out of git by the
`winter-config` block, which `finalize` writes under every mode. `adopt_extensions = "none"` never calls `extra`:
`finalize` leaves extension blocks as they are (managed-content.md). A declaration is applied whole or not at all, and
the path line is kept in every case, so a repository whose declaration fails still stays out of the workspace's
`git status`.

## `ws prune`

`reaggregate` of [prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md) gains `homes`
and `emit`, and its `finalize` calls `extra` per eligible repository exactly as `ws init`'s does, each `Extension` taken
from the survey's set without resolving again, so a prune keeps every block's skill, agent, and declared lines; the same
change lands with `ws init`'s, or each prune would strip the lines and the next `ws init` restore them. Each RepoError
`extra` emits is written through `bootstrap::text` before reaggregate's own line, or as shape C events before the
document under `--json`. Any `false` from `extra` makes `excludes_updated` false, where prune.md has it "whatever its
Finalized"; the exit stays 0, as prune.md, step 10, gives (`modules/workspace/prune_service.py:86-100`,
`modules/workspace/extension_exclude_service.py:171`).
