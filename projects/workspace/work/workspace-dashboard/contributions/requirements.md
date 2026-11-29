# Dashboard contributions requirements

For `epic:workspace-dashboard/contributions`.

## Keep useful extension experiences (product:dashboard-contribution-outcomes)

Extension authors can contribute scoped observations, detail information, and deliberate actions without importing
extension UI code into Workspace; `decision:workspace-dashboard/contributions/contribution-replacement` sets that
boundary and `decision:workspace-dashboard/contribution-scope` owns what the parity build does with existing plugins.

Acceptance:

- Environment/worktree badges, named detail panels, and keybound actions have identifiable owners and remain separable
  from native observations; a contributed badge is never presented as native repository or service status.
- Contributed detail content is distinguishable from built-in information, and one failing panel does not blank the
  remaining detail view.
- Actions can identify workspace, environment, worktree, or standalone selection, including a multi-area action whose
  behavior follows the focused area; environment-wide actions can identify sibling worktrees.
- A contributed action can be rebound by name like a built-in one, and two contributed actions conflict on a key only
  when their areas overlap.
- External action programs may use any language chosen by their owner and can request a deliberate terminal handoff
  without corrupting the dashboard on return.
- Existing command contributions and arbitrary custom screens are explicitly accounted for in the replacement scope;
  badges alone are not described as replacing commands, screens, panels, and actions.
- An unsupported contribution is named with migration guidance; it is not silently omitted or executed through a Python
  compatibility host.
