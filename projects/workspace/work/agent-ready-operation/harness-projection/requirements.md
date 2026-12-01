# Harness projection requirements

For `epic:agent-ready-operation/harness-projection`.

## Protect canonical and local work (product:projection-ownership)

An engineer can reconcile generated harness files without risking canonical extension sources or files outside the
prefixes Winter projects under. Ownership is by prefix, as in the reference tool, under
`decision:agent-ready-operation/artifact-ownership`.

Acceptance:

- Under a live prefix, an artifact is Winter's whoever wrote it, within what the reference tool removes: symlinks in
  `.claude/skills` and `.codex/skills`, any real directory in `.opencode/skill`, and files or symlinks in the agent
  directories are overwritten or pruned, and an edited one is replaced on the next run.
- A real directory in `.claude/skills` or `.codex/skills`, or any directory in an agent directory, is never pruned.
- A skill symlink never replaces an existing path that is not a symlink. As in the reference tool, that refusal is the
  extension's repository error: it stops that extension's remaining skills, harnesses, and skill prune, and the run
  exits 1.
- Canonical sources and files outside live prefixes remain unchanged, including when replacing a legacy symlink to a
  canonical agent with a rendered copy.
- Retracting an opted-out extension skips every prefix a live extension still claims, equal or dash-overlapping.
- A workspace prefix that collides with a standalone entry's configured prefix is a configuration error; prefixes taken
  from manifests or directory names are not cross-checked, as in the reference tool.
- An extension whose manifest no longer loads has no prefix to prune under, so its earlier artifacts are kept; those of
  an extension no longer declared are left to `ws prune`, under `decision:agent-ready-operation/activation-ownership`.

## Reconcile projected artifacts with the extension set (product:projection-reconciliation)

An engineer can repeat `ws init` after changing the extension set and read which skills and agents were added or
withdrawn, without accumulating unexplained projected artifacts.

Acceptance:

- Each run reports every projected skill and agent copy it created, updated, removed, or refused, and nothing it left
  unchanged, under `decision:agent-ready-operation/reconciliation-report`; repeating an unchanged run reports no skill
  or agent change, except a copied skill whose `SKILL.md` keeps CRLF line ends the transform left alone, which is copied
  again on every run, as in the reference tool.
- After an add or an `extension = false` opt-out, that report shows which skills and agents were added and which
  withdrawn. Removing an extension or changing its prefix withdraws nothing, since no live extension claims the old
  prefix; what remains is left to `ws prune` and to removal by hand, as in the reference tool, under
  `decision:agent-ready-operation/activation-ownership`.
- Setting `adopt_extensions = "none"` leaves every projected skill and agent copy in place, as in the reference tool;
  workspace skills are still projected.

## Discover skills on supported harnesses (product:skill-discovery)

A person can use workspace-authored and extension skills through their preferred supported harness without manually
copying skill assets.

Acceptance:

- Claude Code discovers projected skills under `.claude/skills`, Codex under `.codex/skills`, and OpenCode under
  `.opencode/skill`; symlink/copy behavior respects each supported harness's discovery limits.
- A source skill is a child directory containing `SKILL.md`, with its assets retained; default source discovery tries
  `skills` before `.claude/skills`, while an explicit directory replaces fallback.
- Installed names are `<prefix>-<directory>`, except a directory equal to its prefix installs as the bare prefix;
  workspace skills default to namespace `ws` and source `skills` independently of extension adoption.
- Canonical skill names cannot silently defeat namespace naming; OpenCode's copied frontmatter carries the installed
  name while canonical source remains unchanged.
- As in the reference tool, a `SKILL.md` whose frontmatter sets `name` is refused: under `adopt_extensions = "winter"`
  it is that extension's repository error, so none of its skills are projected or pruned on any harness and the run
  exits 1; under `all` it is an `extension_warning` and projection proceeds; in workspace skills it is always a
  repository error, and the workspace-skills exclude block is not written.
- Unchanged projections are not rewritten, changed source content becomes current, and removed skills trigger only
  authorized cleanup; copied assets are not mistaken for a second canonical source.

## Discover agents on supported harnesses (product:agent-discovery)

An engineer can install one canonical agent into each harness's native format and identify the name callers must use.

Acceptance:

- Claude artifacts are Markdown under `.claude/agents`, Codex artifacts are TOML under `.codex/agents`, and OpenCode
  artifacts are Markdown under `.opencode/agent`, each named `<prefix>-<name>` from the agent's resolved name under
  `decision:agent-ready-operation/agent-model-resolution/canonical-compatibility`.
- Claude/Codex expose canonical agent identity; OpenCode invocation identity follows its prefixed filename. Inspection
  distinguishes both identities rather than promising one unqualified invocation name everywhere.
- Agent bodies reach Claude/OpenCode as prompt text and Codex as `developer_instructions`, without copying another
  harness's override block or silently altering the reusable procedure.
- OpenCode agents default to subagent mode unless an accepted native override changes it; model and effort use
  `epic:agent-ready-operation/agent-model-resolution` rather than a projection-specific resolver.
- A dropped tool restriction follows `decision:agent-ready-operation/agent-model-resolution/permission-policy`.

## Recover from incomplete projection (product:projection-recovery)

An engineer can tell what remains installed when a source becomes invalid or projection stops halfway through.

Acceptance:

- Every requested harness render for an agent is validated before any of that agent's copies are changed; a rendering
  failure cannot silently update only the earlier harnesses.
- An agent whose source fails to parse, or whose model fails to resolve, is skipped with a warning naming it and the
  cause, and its earlier copies are pruned on every harness with its prefix's other stale artifacts; no previous copy is
  retained, under `decision:agent-ready-operation/last-good-policy`.
- An agent source that cannot be read, such as one denied permission, ends that extension's agent pass with a repository
  error and skips its agent prune, as in the reference tool, and so does a source that is not valid UTF-8.
- A filesystem failure is reported as that extension's error, the artifacts written before it appear in the run's report
  under `decision:agent-ready-operation/reconciliation-report`, and repeating the run repairs the rest; no all-harness
  transaction is claimed.
- A copied skill is replaced whole, never left half-copied by the process stopping, and never missing except briefly,
  between two renames, on a filesystem that cannot swap two directories in one step; and concurrent runs never leave a
  torn file; nothing excludes one whole run from another, under `decision:agent-ready-operation/write-recovery`.

## Inspect projection health without repair (product:projection-drift)

A person or agent can find stale, missing, conflicted, and orphaned harness artifacts before requesting repair.

Acceptance:

- `skill_drift` and `agent_drift` compare the expected transformed content with current installed artifacts, including
  copied skill assets and agent model/effort changes, as the reference tool's doctor probes do; how `winter doctor`
  prints them is `epic:agent-ready-operation/workspace-diagnostics`'.
- A tier resolution error is reported as its cause, not as an orphaned copy.
- As in the reference tool, `skill_drift` reports a bare-prefix skill as missing, a skill symlink is checked only for
  resolving, not for its target, and an agent whose source fails to parse is dropped, so its existing copy is reported
  as an orphaned copy; with no extension prefix known, every skill entry whose name has a dash, `ws-*` workspace skills
  included, is reported as an orphan.
- Otherwise, an unexpected artifact under a live prefix is reported as an orphan, since prefix ownership claims it.
- `winter agents` shows each agent cell's installed copy as in sync, stale, or missing, as the reference tool does,
  compared as `ws init` would write it, without a separate model resolution policy.
- Inspection never repairs artifacts, runs hooks, or rewrites configuration, and exposes results to
  `epic:agent-ready-operation/workspace-diagnostics` and agent-setting inspection.
