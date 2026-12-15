# Which change needs me?

Proposed dashboard walkthrough. Two environments have the same repositories. Start on `alpha/api`. Which change would
you review first?

```text
 1 Repositories   2 Services   3 Agent Matrix   4 Diagnostics   5 Winter

 Feature worktrees       alpha ●  preview:ready          beta ○  preview:building
 ────────────────────────────────────────────────────────────────────────────────
 api                   ▸ ·       GL !482 ✔ ✗            +3      GL !517 ○ ⟳
 web                     +2      GL !486 ○ ✓            ·
 worker                  2 files                        +1      GL !521 ✔ …

 GL GitLab     ✔ approved   ○ awaiting approval     ✓ passed   ✗ failed   ⟳ running   … pending
 o Open in Neovim    d Diff changes    D Diff environment    m Open MR    Enter Detail
```

## The clean cell is the one to look at

`·` means the checkout is clean and up to date with main. GitLab says the tracked branch has an approved merge request
with a failed pipeline. The failure belongs to `!482`, not the running `!517` next door. `preview:ready` describes the
entire environment, not the health of that pipeline.

Press `m` to open `!482` in the browser. The plugin already knows its URL. There is no second search that might land on
a newer request for the same branch.

If GitLab times out on refresh, the dashboard marks the observation as failed. Git status still works, and `m` cannot
open a stale link.

## Take the right scope into the editor

Back on `alpha/api`, press `o` to restore its editor session. Move to a standalone repository and the same key opens
that repository. These are the nine bindings from the personal Neovim plugin:

| Key | What opens in Neovim                                                       |
| --- | -------------------------------------------------------------------------- |
| `o` | The focused worktree or standalone repository, with its session            |
| `a` | Changes against the workspace main branch on `origin`                      |
| `e` | Changes against `HEAD~1`                                                   |
| `d` | Uncommitted changes in the selected worktree                               |
| `f` | Comparison with the closest sibling environment for this repository        |
| `u` | Incoming commits on the tracking branch                                    |
| `A` | Committed changes across the environment since each merge base with `main` |
| `S` | The same comparison against `master`                                       |
| `D` | One multi-repository view of all uncommitted changes in this environment   |

Here `d` has nothing to show in `api`. `D` finds the two changed files in `alpha/worker` without including anything from
`beta`. The plugin owns the comparison and editor behaviour. Winter supplies the selection.

See [how the author connects these pieces](./author.md) and [Rex, clipboard and Jira examples](./ideas.md).
