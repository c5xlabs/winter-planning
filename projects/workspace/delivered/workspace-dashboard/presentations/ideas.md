# One selection, three shortcuts

```text
                     alpha                                  beta
 Tracking branch     feature/jira-40513/retry               feature/jira-40602/receipt
 api               ▸ +3   GL !482 ✔ ✗                       +1   GL !517 ○ ⟳

 o Neovim     T Rex     y Copy…     W Jira     m Open MR
```

Proposed personal bindings for the [dashboard walkthrough](./review.md).

## Return to the right Rex terminal

Press `T` on `alpha/api` to raise Rex and return to the terminal for that checkout, scrollback intact. If there is no
matching terminal, open one in `alpha/api`. The same key on `beta/api` goes to a different shell. Match by absolute
worktree path, not repository name. The integration still needs to verify how Rex exposes session selection.

## Copy without leaving Winter

Press `y` to see the available second keys. `yp` copies the absolute path, `yb` the branch, `yu` the remote URL and `yc`
the commit SHA. A plugin that already knows the MR link can offer `ym` next to its `m` action. Confirm success in the
footer without showing the copied value, and keep focus on the cell.

## Open the story behind the environment

Press `W` on alpha to open `JIRA-40513` in the browser. The plugin reads the issue key from the tracked feature branch.
If the environment tracks several stories, show the choices rather than opening the first match.
