# Cell and header observations

## Interfaces

Observation messages extend the [plugin protocol](../../../delivered/workspace-dashboard/actions/spec.md) under
`decision:workspace-dashboard/plugin-protocol`.

Under `engineering:read-only-observers`, Winter invokes enabled observers on open and refresh to collect data, without
dispatching actions or applying changes from replies. Observer programs must only read the workspace and the external
systems they observe. A grant enables program execution; it does not enforce read-only access.

```toml
# In the gitlab declaration
[[observations]]
id = "mr"
scopes = ["worktree"]
command = ["python3", "gitlab.py", "observe"]

[[actions]]
id = "open-mr"
title = "Open MR"
scopes = ["worktree"]
key = "m"
requires = "mr"
command = ["python3", "gitlab.py", "open"]
mode = "background"
```

```text
# product:dashboard-contribution-outcomes
observations require scopes from {environment, worktree}. A requires value names an observer in this plugin;
  every declared action scope must be observed. Unknown, unsupported or invalid prerequisite → disable and report.
Observe = {version:1, kind:"observe", id:string, workspace:Workspace, items:[{ref:string, selection:Subject}]}
Subject = {scope:"worktree", environment:{name:string,path:absolute_path}, repository:Worktree}
        | {scope:"environment", environment:Environment}
          scope environment → one item per header; scope worktree → one per present worktree
Result  = {ref:string, spans:Span[], target?:object} | {ref:string, empty:true} | {ref:string, error:string}
Reply   = {items:Result[]}             # one per requested ref; missing or duplicate → failed item; unknown → discard
```

```json
{
  "items": [
    {
      "ref": "a",
      "spans": [
        {"text": "!482", "tone": "accent"},
        {"text": " ✔", "tone": "success"},
        {"text": " ✗", "tone": "error"}
      ],
      "target": {"url": "https://gitlab.example/team/api/-/merge_requests/482"}
    },
    {"ref": "b", "empty": true},
    {"ref": "c", "error": "GitLab timed out"}
  ]
}
```

## Flows

```text
# engineering:dashboard-data-authority, product:linked-cell-actions
overview and worktree detail each own results for their accepted environment snapshots, not cursor changes
start native refresh → invalidate targets AND outstanding read tokens, mark old data stale
  native failure keeps it stale and non-actionable. On hiding or closing a screen revoke its targets and
  cancel outstanding reads; on return refresh before enabling linked actions.
accept native snapshot → replace stale with loading → batch per observer off the input loop
  use each screen's configuration; no native git re-probe per plugin, no observer on a layout-only change
  send present subjects once in display-independent configuration order; omit the sibling list from worktree
  observations. Split before the shared byte limit. The observer run owns its remaining chunks and queues
  only its next chunk through the shared scheduler, under the same read key and refresh generation.
  After a chunk succeeds or fails, apply its outcome and queue the next if the run is still current.
  A newer refresh or closed screen drops the old run's remaining chunks and ignores late completions.
  One oversized subject fails locally; continue with others. No partial environment list on a failed probe.
  issue opaque refs per request, hold mapping only in host memory:
ref → (screen instance, generation, owner, observer, scope, path, branch, upstream, head)
  header identity includes the ordered member identities. Missing worktree → no ref; failed probe → unavailable.
reply → reject stale generation or changed selection identity → atomically replace spans and target per ref
      → require exactly one result alternative; nonempty visible spans before accepting a target
      → empty clears without an error mark; unknown fields cannot change source, native state or routing
      → malformed item, error or missing: clear target, show owner + failure mark
      → bad envelope, timeout or nonzero exit: fail this batch only; drop refs when the screen closes
draw → native status first, even for clean cells → owner-labelled spans sorted by owner and observer
     → rows/columns: decorate environment label and worktree cells; list: environment and status fields
     → detail: decorate header and show a separate contributions column beside native Git status
      → clip by display width with ellipsis; selected detail shows wrapped full text; escape controls
      → after successful presentation record which observations had all their spans visible for each subject
      → a truncated or off-screen observation earns no action permission; detail can show the full observation
key → match requires within owner and selected subject to an observation in the last presented frame
    → require that exact observation to still be current, including its generation and header membership
    → hold a revocable lease on it, not on cursor coordinates. Invalidate on replacement, refresh, resize,
      or when the frame no longer shows that observation in full.
    → atomically consume the permission before launch; invalidation winning the race means refusal
    → a later refresh cannot replace an already dispatched payload; a new press requires fresh validation
    → stale, clipped, not yet drawn or no target: explain and do not launch
    → valid: copy target into this action request only; never render, log or persist it
```
