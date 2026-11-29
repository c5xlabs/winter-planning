# Workspace overview engineering requirements

For `epic:workspace-dashboard/overview`.

## Local error evidence (engineering:dashboard-error-accounting)

Captured errors preserve structured causes and target attribution independently of notification deduplication;
deduplication cannot suppress the retained occurrence. Retention and truncation follow
`decision:workspace-dashboard/overview/error-retention`, and clear removes both visible history and its
notification-suppression state without affecting operation state. Serves `product:dashboard-error-history`.
