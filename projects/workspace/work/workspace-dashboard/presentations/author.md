# What would I have to write?

Proposed examples for the [dashboard walkthrough](./review.md). The names, keys and messages illustrate the drafts; they
are not configuration for the released binary.

## Take the selection into another app

Start with the thing the operator would have to find twice. Winter knows which worktree is selected. The plugin knows
which editor window, terminal session or browser page belongs to it. Some destinations need only the checkout path.
Others need a specific identifier that the plugin discovered when it decorated the cell.

```text
Selection       What the operator sees      Private target                 On keypress
alpha/api       api                         worktree path                  restore its Neovim session
alpha/api       GL !482 ✔ ✗                 URL for !482                   open that merge request
alpha/api       T Rex                       worktree path                  focus its terminal session
```

Keep the app-specific lookup and window reuse in the plugin. When a target expires, say so instead of opening a
different session in the same directory. See [Rex, clipboard and Jira examples](./ideas.md).

## Bring two shortcuts from dotfiles

Keep the declaration, adapter and editor helpers together in `~/.config/winter/plugins/nvim/`. Winter can show the
shortcuts without starting Python.

```toml
# winter-plugin.toml
version = 1
id = "nvim"

[[actions]]
id = "open"
title = "Open in Neovim"
key = "o"
scopes = ["worktree", "standalone"]
command = ["python3", "nvim.py", "open"]
mode = "background"

[[actions]]
id = "diff-env"
title = "Diff environment"
key = "D"
scopes = ["worktree"]
command = ["python3", "nvim.py", "diff-env"]
mode = "background"
```

Press `o` on the standalone `docs` repository and the adapter reads this on standard input:

```json
{
  "version": 1,
  "kind": "action",
  "id": "open",
  "workspace": {"root": "/work/team", "main_branch": "main"},
  "selection": {
    "scope": "standalone",
    "repository": {"name": "docs", "path": "/work/team/docs", "main_branch": "main"}
  }
}
```

The adapter below assumes the existing editor helpers have been extracted into `editor.py` alongside these files. Socket
discovery, preferring Neovide over a headless test instance, session restoration and CodeDiff stay there.

```python
# nvim.py
import json
import sys

from editor import diff_uncommitted, open_session

request = json.load(sys.stdin)
selection = request["selection"]
if request["id"] == "open":
    repo = selection["repository"]
    label = repo["name"]
    if selection["scope"] == "worktree":
        label = f'{selection["environment"]["name"]}/{label}'
    open_session(repo["path"], label)
elif request["id"] == "diff-env":
    diff_uncommitted([wt["path"] for wt in selection["environment"]["worktrees"]])
```

The personal binding `plugin.nvim.open` is one action even though its label comes from two kinds of selection. `D` uses
the supplied worktrees instead of guessing from directory names. See the
[action protocol](../../../delivered/workspace-dashboard/actions/spec.md).

## Pair the GitLab cell with a shortcut

For a workspace plugin the personal grant in `~/.config/winter/dashboard.toml` looks like this:

```toml
[[enable]]
workspace = "/work/team"
directory = "/work/team/.winter/plugins/gitlab"
id = "gitlab"
```

This enables that directory's programs, including automatic reads and future updates. Personal plugins installed in
dotfiles need no workspace entry. Restart the dashboard to pick up changes.

Observers must leave the workspace and the systems they query unchanged. Winter does not sandbox them.

The GitLab author declares [an observer and an action](../contributions/spec.md) in the same plugin. For each worktree
the observer matches its remote project and upstream branch. It can reuse one GitLab lookup for matching worktrees.

```text
Winter → gitlab.observe     a = alpha/api, upstream origin/feature/revision
                            b = beta/api,  upstream origin/feature/settings

GitLab → Winter             a = !482 (accent)  ✔ (success)  ✗ (error)    target = {url: …/482}
                            b = !517 (accent)  ○ (muted)    ⟳ (warning)  target = {url: …/517}

Press m on alpha/api
Winter → gitlab.open-mr     selection = alpha/api, target = {url: …/482}
```

Python used to keep the MR URL in the decorator's in-memory cache. Here the observer can exit. Winter carries the
private target alongside the visible text and gives it back only to the matching action on that worktree.

## Where does an older Python plugin go?

| Legacy registration | Proposed migration                                                                     |
| ------------------- | -------------------------------------------------------------------------------------- |
| Action callback     | Read the selection as above. Use terminal mode for a tool that needs `suspend`.        |
| Decorator           | Return styled spans and an optional private target.                                    |
| Rich panel          | Show a short observation and open detailed results with an action.                     |
| Click command       | Run a separate CLI, optionally bound to an action. Winter does not import the command. |
| Textual screen      | Launch a separate terminal program from a terminal-mode action.                        |
