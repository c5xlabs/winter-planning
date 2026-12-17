# Dashboard contributions engineering requirements

For `epic:workspace-dashboard/contributions`.

## Brief requirements

- engineering:read-only-observers — Winter may invoke enabled observers automatically to read state; it never invokes
  actions on open or refresh. Observer authors must not modify the workspace or the external systems they observe. The
  host does not sandbox those programs. Serves `product:dashboard-contribution-outcomes`.
- engineering:contribution-failure-isolation — A contributed program that fails, hangs, or returns malformed data
  affects only its own observation or action. Serves `product:dashboard-contribution-outcomes` and
  `product:workspace-dashboard/actions/selection-actions`.

## Runtime-independent contributions (engineering:dashboard-data-authority)

Contribution observations cross the external-code boundary as data with source attribution, not live runtime objects,
callable handlers, imported command objects, or UI classes. Applying malformed returned data cannot alter native state
or claim another contributor's identity; this does not sandbox the program's own effects. The replacement accounts
separately for legacy commands, screens, panels, decorators, and actions. Serves
`product:dashboard-contribution-outcomes`, `product:linked-cell-actions` and
`product:workspace-dashboard/actions/plugin-migration`.
