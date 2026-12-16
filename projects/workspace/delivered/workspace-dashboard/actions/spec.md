# Dashboard plugin and action protocol

## System

```text
# v1: decision:workspace-dashboard/plugin-sources, decision:workspace-dashboard/plugin-protocol
# product:plugin-shortcuts
open_session → read declarations only once → group enabled sources by id → register by (plugin, kind, local id)
  workspace   <root>/.winter/plugins/<id>/winter-plugin.toml
  personal    ~/.config/winter/plugins/<id>/winter-plugin.toml
  extension   <extension.source>/winter-plugin.toml

extension eligibility: extensions::resolve → adopts(..., Contribution::Dashboard)
  same gate as Hooks (Adopted with manifest, mode not Off); use the source checkout, never an env worktree
personal: enabled by installation under the operator's home, including symlinked dotfiles
workspace and extension: require an exact (canonical workspace root, canonical plugin directory, plugin id)
  in ~/.config/winter/dashboard.toml, read from the launch home only, never merged from the workspace
  [[enable]] records have absolute workspace and directory strings and an id string
  no home → no personal sources or grants; missing grant file → no grants; malformed file → report, no grants
  grant trusts code and updates at that location, not a sandbox; never follow a changed root to a new location
  compare canonical paths with literal grant strings. Recheck registered directory identity before each launch;
  if the source moved or disappeared, refuse and request restart. Never discover new code on refresh.
disabled → show owner, source path and reason in Diagnostics; no child or binding, no shadowing an enabled id

Duplicate enabled plugin id → name all sources, disable all matches; no fallback to an unintended executable.
Invalid TOML, invalid identity or unsupported version → identify file, id and supported version; skip that plugin.
Legacy plugin.py or unresolved plugin.* binding → identify path or key and migration guide; never import to inspect.
Session key = (source kind, canonical directory, plugin id); cwd is this directory, argv[0] follows Program::Argv.
Diagnostics → p toggles a separate, scrollable plugin inventory, Esc returns to history
  show enabled and rejected sources, effective keys by area, and migration hints. Keep it out of failure history.
  legacy scan includes standalone plugin.py even without a Winter manifest; a matching replacement never imports it.
```

For `product:plugin-migration`, `context dashboard` documents the declarations, trust scope, bindings and failures,
including these [migration cases](../../../work/workspace-dashboard/presentations/author.md). Diagnostics point there by
topic name.

## Domain

```text
# JSON types shared by actions and observations. Only the host assigns ref and owner.
Workspace   = {root: absolute_path, main_branch: string}
Repository  = {name: string, path: absolute_path, main_branch: string|null}
Worktree    = Repository & {branch: string|null, upstream: string|null, head: string|null}
Environment = {name: string, path: absolute_path, worktrees: Worktree[]}
Selection   = {scope:"workspace"}
            | {scope:"environment", environment:Environment}
            | {scope:"worktree", environment:Environment, repository:Worktree}
            | {scope:"standalone", repository:Repository}
Context     = {version:1, workspace:Workspace, selection:Selection}
Span        = {text:string, tone:"normal"|"muted"|"accent"|"success"|"warning"|"error"}
Command     = nonempty string array; nonempty executable; reject NUL; no shell interpolation
Outcome     = Success | Refused(reason) | LaunchError | Deadline | Cancelled | Limit | IncompleteInput
            | InvalidReply | Exit(status)

Collect once alongside the native probes when plugins need it, under engineering:bounded-fan-out:
  branch = local name (null detached), upstream = full remote-tracking short name, e.g. origin/feature/jira-40513
  (null unset), head = full commit object id (null unborn). Do not conflate probe failure with null.
  environment.worktrees includes the selected worktree and all present siblings in configuration order.
  Omit absent worktrees; if membership or a member's identity is unreadable, refuse actions requiring that list.
  Standalone identities are declared name and absolute path, not implicit repositories sharing a screen.
  Never serialize paths lossily. Invalid UTF-8 or an oversized request → local unavailable result, never truncate.

All plugin output is data: escape controls and newlines in single-line fields, measure terminal cells, clip at
  grapheme boundaries. Use host palette roles only. Host supplies immutable owner labels outside plugin text.
```

## Interfaces

```toml
# product:selection-actions — winter-plugin.toml
version = 1
id = "nvim"

[[actions]]
id = "open"
title = "Open in Neovim"
scopes = ["worktree", "standalone"]
key = "o"
command = ["python3", "nvim.py", "open"]
mode = "background"
```

```text
v1 file: UTF-8 TOML via toml; version integer 1, id, optional arrays actions/observations
  local/personal directory basename = id; no duplicate (kind, local id) within a plugin
  each item requires id, command; actions also require title, key, scopes, mode; requires is optional
  titles are nonblank single-line strings; scopes are distinct nonempty subsets of the specified names
  invalid top-level scalar → reject file; unknown contribution array → name and skip it
  malformed entry or unknown item field → skip that entry, not its siblings
  duplicate local ids disable all duplicates of that kind; unsupported requires never becomes unconditional
  report rejected entries in Diagnostics with owner, file, offending key and remedy, not raw command values

binding id = plugin.<plugin id>.<action id>   # each id: [a-z][a-z0-9-]*
scopes from focus, most specific declared scope wins (one dispatch):
  worktree cell or worktree detail row → worktree > environment > workspace
  environment label or absent worktree with known environment → environment > workspace
  declared standalone table row or its detail → standalone > workspace
  repository-only label, root or implicit table row or its detail → workspace
  loading without a snapshot, other tabs → none
  use logical environment/repository identities across all three layouts, never row offsets
  unavailable or stale target → no fallback to another scope

resolve [keybindings.bindings] by full quoted id, using keymap::spec leader, modifiers, sequences and timeoutlen
  invalid override → report, try declared key; invalid default → unbound with report
  keep native keymap resolution intact; compile plugin bindings per eligible focus, not just ScreenKind
  fixed exits, tab navigation, screen-owned keys and resolved native bindings win over any plugin binding
  reject reserved first keys, hard exits anywhere, and exact or prefix conflicts with a native binding
overlapping plugin bindings → report both ids; suppress only the conflicting areas until rebound
  plugin-only prefixes: show continuations; exact match with longer candidates waits for timeout
  feed and fire_due both emit handles. On mismatch use the keymap's held-match rule then process the new key
  afresh; drop a second resolved action if the first changed the active context.
  clear pending sequence on screen, focus, target or generation change; never replay it on a new selection
render effective owner/title/key in footer; full bindings and source paths in Diagnostics
request = Context & {kind:"action", id:string, target?:object}
target = absent unless the action declares a required observation (see contributions)
```

| Mode         | Input                              | Completion                                                                |
| ------------ | ---------------------------------- | ------------------------------------------------------------------------- |
| `background` | One JSON request on stdin then EOF | Exit 0 succeeds; report nonzero status. No controlling terminal.          |
| `terminal`   | Request on fd 3; stdio on terminal | Suspend input, restore cooked mode, wait, restore dashboard in all cases. |

## Flows

```text
# Host boundaries: engineering:domain-io-boundaries, engineering:external-code-boundary
core dashboard Session owns registry and opaque numeric plugin handles (not leaked &'static strings).
Extend Fed with a plugin handle; resolve labels from the session. The binary binds the OS ports.
Core Work owns worker tickets, cancellation and joins. Add a program-port exchange for piped JSON:
  exchange(argv, cwd, request, limits, cancellation) → typed Outcome plus bounded reply bytes
  adapter in programs.rs; existing Stdin::Inherit/Null and run-to-completion calls are insufficient
  Program::Argv lookup; inherit invocation snapshot, no service env resolution; no raw data in spans
  start background actions and observers in a new POSIX session with no controlling terminal
  pass only the request and output pipes as stdio; close stdin at EOF and drain both outputs concurrently
  if session isolation fails, refuse the launch; never fall back to the dashboard's session
  the spawned session leader owns the group used for cancellation; this separation is not a sandbox

# engineering:plugin-action-tracing
keypress → capture accepted screen snapshot, effective selection and target as one immutable request
         → take Work's session-wide mutation slot or report busy (assume:plugin-action-admission); never queue
         → off-loop, verify configured paths, branch, upstream, head and applicable membership against disk
         → changed or unreadable selection: refuse; navigation after capture never retargets a request
         → for linked actions also validate the captured observation lease immediately before dispatch
         → dispatch once; do not retry a side effect or supersede an action on refresh
         → SESSION completion, not screen-scoped: notify with original plugin, action title and outcome
           even if the initiating screen closed. On failure record the typed reason in history.
         → release slot after reap; keep current focus; never claim success on interruption
  trace from admission through completion as linked dashboard plugin action; no argv, payloads or child output
  in spans (engineering:observability-isolation)
  run preflight and launch under the action root's tracer. For background and terminal launches, apply
  trace::lay_context with the action root's child context to the program call's environment overlay and removals.
  With a recorded root, replace inherited TRACEPARENT and replace or remove TRACESTATE to match the root.
  Without a recorded context, leave the invocation snapshot unchanged per the existing tracer contract.

# One-shot defaults for background actions and observation batches
stdin: UTF-8 JSON; observation stdout: one JSON document; drain and discard action stdout and all stderr
  count before discarding; never forward raw streams to dashboard diagnostics, history or tracing
deadline: 10 s from spawn; request and stdout each ≤ 1 MiB; at most 4 concurrent one-shot children
read key = (screen instance, owner, observer id); a refresh submits one series per read key
  a newer series replaces the pending series and cancels any in-flight chunk for the same key
  a continuation queues the next chunk of the same live series without replacing or cancelling the series
  allow one chunk per key at a time; enqueue a continuation at the back of the FIFO after releasing its slot
  keep one slot available for deliberate actions; coalesce newer series before creating workers
timeout, excess output, invalid response or exit failure → stop and reap child; isolate failure by request
cancel, timeout or dashboard quit → signal owned group, kill after 500 ms grace, close pipes and join all workers
  never wait for inherited pipes past deadline. If stdin closes before request delivery, return IncompleteInput
  even on exit 0; keep Deadline or Cancelled when either condition stopped delivery.

terminal mode: admission and validation as above → hand off on the event loop via Terminal
  the binary's Terminal adapter stops polling, restores cooked modes, and prepares the actual tty for fds 0..2
  and a read-only fd 3 backed by an unlinked private file rewound to the start, even with redirected stdout
  only the program adapter in programs.rs spawns, waits, signals and reaps; it takes prepared descriptors as
  launch inputs, maps them to child fds 0..3, and preserves no other dashboard descriptors
  the adapter starts an owned child group in the dashboard's session. The binary owns foreground transfer:
  coordinate launch so the child cannot run the plugin before its group has the foreground
  on a failed transfer, stop or shutdown the program adapter terminates and reaps the owned child
  on spawn error, exit, signal or stop the binary restores the parent foreground group and saved modes
  no interactive deadline. Pass the dashboard's deferred Interrupts handle into the program wait. Check pending
  before starting and throughout the wait using the adapter's bounded interrupt polling, even with input suspended.
  On a pending interrupt, cancel the owned group, escalate after the teardown grace if needed, and reap.
  Return Cancelled; restore the parent foreground group and modes before letting dashboard shutdown proceed.
  On an ordinary return, re-enter modes, clear held keys, invalidate the frame and repaint at current size.
  On failed re-entry undo partial changes and return terminal error rather than poll a broken tty.
```
