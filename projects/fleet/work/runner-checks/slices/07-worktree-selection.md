---
name: worktree-selection
code:
  - blizzard/src/blizzard/runner/environments/provider.py::IWorkspaceProvider
  - blizzard/src/blizzard/runner/environments/internal/basic_provider.py::BasicWorkspaceProvider
  - blizzard/src/blizzard/runner/environments/internal/winter_provider.py::WinterWorkspaceProvider
---

# Resolve worktrees and inspect changes

Implement [execution Domain](../spec/execution.md#domain) for `product:execution-location` and
`product:changed-repositories`, enforcing `engineering:workspace-binding` and `engineering:effective-base`.

## Change

- Match permitted transport, host, port and full path from the provider-local CheckTarget; use fixtures independent of
  the HTTP plan client.

- Resolve workspace and repository roots on held bindings in both providers, independent of agent spawn roots.
- Add read-only commit reachability and worktree inspection with explicit failure on incomplete evidence.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/runner/environments/test_check_roots.py`): identical owner and
  repository on two forges select only the configured origin. A lone wrong-forge binding fails before launch.

- `blizzard:component-test-scoped` (`tests/component/runner/environments/test_check_roots.py`): distinguish ahead,
  behind, diverged but tree-identical and clean histories; include staged, unstaged, renamed, deleted and untracked
  files, excluding ignored files alone.
- `blizzard:component-test-scoped` (`tests/component/runner/environments/test_check_roots.py`): missing refs, ambiguous
  or escaping paths and unreadable directories, including status exiting zero with a warning, fail closed. Verify
  separate environments and root selection.
- `blizzard:winter-binding`: verify Winter's acquired worktree and origin mapping.
