# Context entry

What each harness reads at the workspace root, and which writer owns each file. Projection writes no context file of its
own: every generated entry point is a contract other leaves own, and this leaf only places them per harness.

## System

```text
# product:harness-context-entry, engineering:context-write-authority
file               written by                                                   read by
AGENTS.md          authored; its winter-workspace/safety block alone by         Codex and OpenCode natively; Claude Code
                   agents_md::refresh, managed-content.md                       through CLAUDE.md
CLAUDE.md          authored; created as "@AGENTS.md\n" when absent by           Claude Code
                   ws create (managed-content.md, shim); never rewritten
AGENTS.winter.md   context_file::render, extension-management's                 whoever the authored AGENTS.md imports
                   context-file.md                                              it for; Claude Code through @AGENTS.winter.md
AGENTS.local.md    authored, never written                                      as AGENTS.md imports it
CLAUDE.winter.md   nobody: never read, written, or removed                      —
                   # decision:agent-ready-operation/harness-projection/legacy-shim
```

The eager safety text inside `AGENTS.md` is `eager_text()` of
[context-navigation](../../../../delivered/agent-ready-operation/context-navigation/spec.md), Eager text for bootstrap,
so a harness that follows no `@` import and runs no session-start command still reads it whole; the managed block, the
shim, and their conflicts are
[managed-content.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md). Eager,
lazy, and project-worktree rows, the project row that never names a source checkout as the active copy, and the file's
retention when no row renders are [context-file.md](../../extension-management/spec/context-file.md). With
`adopt_extensions = "none"` no step here writes anything. The reference deletes a `CLAUDE.winter.md` on every `ws init`
and reports `claude_winter_stale_removed` (`modules/workspace/extension_agentsmd_service.py:105-118`); that event and
its removal are the registered deviation the legacy-shim decision records.
