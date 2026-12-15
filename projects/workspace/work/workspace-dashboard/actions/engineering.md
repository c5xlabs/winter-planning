# Dashboard action engineering requirements

For `epic:workspace-dashboard/actions`.

## Brief requirements

- engineering:plugin-action-tracing — With tracing on, each contributed action runs under its own
  `dashboard plugin action` root, as `engineering:workspace-dashboard/dashboard-session-tracing` defines a root.
