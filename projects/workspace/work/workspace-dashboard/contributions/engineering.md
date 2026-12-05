# Dashboard contributions engineering requirements

For `epic:workspace-dashboard/contributions`.

## Brief requirements

- engineering:contributed-action-tracing — With tracing on, each contributed action runs under its own
  `dashboard plugin action` root, as `engineering:workspace-dashboard/dashboard-session-tracing` defines a root.
- engineering:contribution-failure-isolation — A contributed program that fails, hangs, or returns malformed data
  affects only its own observation, panel, or action. Serves `product:dashboard-contribution-outcomes`.

## Runtime-independent contributions (engineering:dashboard-data-authority)

Contribution observations and view descriptions cross the external-code boundary as data with source attribution, not
live runtime objects, callable handlers, imported command objects, or UI classes. Applying malformed returned data
cannot alter native state or claim another contributor's identity; this does not sandbox the program's own effects. The
replacement accounts separately for legacy commands, screens, panels, decorators, and actions. Serves
`product:dashboard-contribution-outcomes`.
