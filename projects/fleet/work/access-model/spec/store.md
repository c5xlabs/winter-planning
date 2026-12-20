# Store

Every table here is the tenant's and carries `tenant_id`, stamped by the store. The tables arrive in several additive
Alembic revisions on the hub, each in the change that also writes its rows, so no row goes missing between a revision
and its first writer:

| Revision              | Adds                                                               | Migration steps |
| --------------------- | ------------------------------------------------------------------ | --------------- |
| Roles and grants      | `roles`, `role_verbs`, `grant_facts`, the columns of `invitations` | 1, 2            |
| Actors by id          | Nothing                                                            | 6               |
| Acts                  | `acts`                                                             |                 |
| Accountable people    | `accountable_facts`                                                | 3, 4            |
| Step starts           | `step_starts`                                                      | 5               |
| Automation identities | `automation_identities`                                            |                 |

## Tables

| Table                   | Columns                                                                                                                                                                                                                | Keys and indexes                                                                                                                    |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `roles`                 | `role_id`, `name`, `builtin` null, `revision`, `created_at`, `removed_at` null                                                                                                                                         | PK `role_id`; unique `(tenant_id, name)` where `removed_at` is null; unique `(tenant_id, builtin)` where not null                   |
| `role_verbs`            | `role_id`, `verb`                                                                                                                                                                                                      | PK `(role_id, verb)`; none for `admin`                                                                                              |
| `automation_identities` | `identity_id`, `name`, `project_id` null, `created_by`, `created_at`, `removed_at` null                                                                                                                                | PK `identity_id`; unique `(tenant_id, name)` where live                                                                             |
| `grant_facts`           | `id`, `holder_kind` `user` or `identity`, `holder_id`, `project_id` null, `role_id` null to revoke, `set_at`, `set_by`                                                                                                 | `(tenant_id, holder_kind, holder_id, id)`, `(tenant_id, role_id)`                                                                   |
| `accountable_facts`     | `id`, `subject_kind`, `subject_id`, `project_id` null, `user_id`, `cause`, `set_at`, `act_id` null                                                                                                                     | `(tenant_id, subject_kind, subject_id, id)`, `(tenant_id, user_id, id)`                                                             |
| `acts`                  | `act_id`, `at`, `kind`, `verb` null, `project_id` null, `subject_kind`, `subject_id`, `subject_name`, `chunk_id` null, `user_id` null, `identity_id` null, `identity_name` null, `via`, `via_id` null, `via_name` null | PK `act_id`; `(tenant_id, at, act_id)`, `(tenant_id, chunk_id, at)`, `(tenant_id, identity_id, at)`, `(tenant_id, via, via_id, at)` |
| `step_starts`           | `start_id`, `chunk_id`, `node_id`, `entered_by`: the transition, migration, restart, or claim that began the visit, `user_id`, `started_at`, `ended_at` null                                                           | PK `start_id`; unique `(tenant_id, chunk_id, entered_by)` where `ended_at` is null                                                  |
| `invitations`           | gains `role_id`, `project_id` null; `role` is read no more                                                                                                                                                             |                                                                                                                                     |

`grant_facts` follows today's `membership_facts`: the newest fact per `(holder, project_id)` is in force. The global
`membership_facts` stays, and answers only whether a person belongs to a tenant: its `role` keeps the tenant-wide
built-in role, or `guest`, for a hub rolled back to the release before. User ids carry no foreign key, since `operator`
is no user. `roles`, `grant_facts`, `role_verbs`, and the invitations are `reach: tenant`; the member and identity views
filter by area themselves. `automation_identities`, `accountable_facts`, and `acts` are `reach: project`, and
`step_starts` `reach: chunk`.

## Migration

```text
product:carry-over. One transaction per tenant and revision; running it again changes nothing.
1. Seed guest, contributor, admin from today's ROLE_PERMISSIONS, contributor gaining garden:triage.
2. For each membership in force: one grant_facts row, the same role at the tenant, its set_at and set_by kept.
   invitations.role_id from role.
3. The tenant's person = the member with the highest of admin, contributor, guest; then the one whose current unbroken
   membership began first; then the lowest user id. With no members: "operator".
4. Every chunk, finished ones included, and every cadence: one accountable_facts row, cause carried-over.
5. A step_starts row for every chunk standing at a node it has started.
6. In every *_by column of a tenant-owned table but graph_nodes.judged_by, write the id of the user whose username it
   holds. A value that is already a user id stays, as the garden, graph, and invitation columns hold today, and so does
   one that matches no user (operator, fold, hub, migration).

downgrade: each revision drops what it added; step 6's turns its ids back into usernames.
```

A tenant created later is seeded with the three roles in the transaction that creates it.

```python
def adopt_operator_work(tenant: TenantId) -> None:    # product:no-sign-in
    # Everything whose person is "operator" is written carried-over to the person step 3 picks; with no members, nothing.
    # Runs for every open tenant at each boot under auth.mode = "oauth", and in the transaction that gives a tenant
    # its first member holding admin.
```
