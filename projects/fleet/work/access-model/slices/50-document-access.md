---
name: document-access
external: github:c5xlabs/winter-fleet#3157
depends-on:
  - cli-grants
  - board-roles
  - board-members
  - board-identities
  - config-apply-verbs
---

# Operator docs for roles and areas

Explains verbs, roles, areas, and identities to the people who run a hub. It covers `product:verbs`, `product:roles`,
`product:area-grants`, `product:project-areas`, and `product:automation-identities` as built.

## Change

- The tenants page owns roles, areas, granting, moving a role, and what a member of one project sees. Beside the roles
  it lists today, a table of verbs says which acts each allows on the board and the CLI.
- The human sign-in page covers who may sign in to a runner, and the project, configuration, cadence, and board pages
  name the verbs they now need.
- A page on automation identities says what one narrows and what it never adds.
- Each part that needs `project-access` says so.

## Acceptance

- The table of verbs and the built-in roles equals the code's. A guard test beside the existing permission-table one
  checks it. Verify with `blizzard:unit-test-scoped`.
- Every command and route the pages name exists, and every reference resolves. Verify with `blizzard:docs-references`.
