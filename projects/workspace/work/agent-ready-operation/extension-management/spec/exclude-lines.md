# Exclude lines

The `extra` lines of an eligible block of the workspace exclude file: what follows the path line that
[managed-content.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md), The
workspace exclude file, writes. The eligible set, its order, and the path line are `eligible` of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), standalone
target, and `ws prune`'s `reaggregate` builds the same lines. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/extensions/exclude_lines.rs — product:extension-assets, engineering:exclude-authority
// The extra lines of one eligible repository, and whether its declarations held. false fails the run: the caller
// ands it into the target's success. A RepoError event, repo the repository's name, precedes every false and every
// dropped declaration below; the one RepoError that leaves true is listed in activation.md, Non-failing RepoError
// events.
pub(crate) fn extra(ports: &Ports<'_>, workspace: &Workspace, repository: &Extension, emit: &mut Emit<'_>)
    -> Result<(Vec<String>, bool), Termination>;
```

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

rule(kind)                                                  # epic:agent-ready-operation/artifact-space owns space_dir
  d := normalize(space_dir(kind)), r := normalize(root)     # lexical: "." and ".." folded, no link resolution
  d == r                                                    -> the error above
  d not under r                                             -> None, no message
  -> "/" + each component of d relative to r, escaped, joined by "/" + "/"
escaped(component)  "\" before each of \ * ? [ ]; then a trailing space becomes "\ "
```

Looking up a space kind creates no directory. Personal overlays under `.winter/config/` are kept out of git by the
`winter-config` block, which `finalize` writes under every mode. `adopt_extensions = "none"` never calls `extra`:
`finalize` leaves extension blocks as they are (managed-content.md). A declaration is applied whole or not at all, and
the path line is kept in every case, so a repository whose declaration fails still stays out of the workspace's
`git status`.
