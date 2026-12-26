# Store

Every table here is the tenant's and carries `tenant_id`, stamped by the store. The tables arrive in several additive
Alembic revisions on the hub, each in the change that also writes its rows, so no row goes missing between a revision
and its first writer. The hub's revisions form one line, so no two of these are built at once, and they land in this
order:

| Revision              | Adds                                                                                                | Migration steps |
| --------------------- | --------------------------------------------------------------------------------------------------- | --------------- |
| Actors by id          | Nothing                                                                                             | 6               |
| Roles and grants      | `roles`, `role_verbs`, `grant_facts`, the columns of `invitations`, any index a narrowed read lacks | 1, 2            |
| Step starts           | `step_starts`                                                                                       | 5               |
| Acts                  | `acts`                                                                                              |                 |
| Accountable people    | `accountable_facts`                                                                                 | 3, 4            |
| Automation identities | `automation_identities`                                                                             |                 |

## Tables

| Table                   | Columns                                                                                                                                                                                                                                                            | Keys and indexes                                                                                                                            |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `roles`                 | `role_id`, `name`, `builtin` null, `revision`, `created_at`, `removed_at` null                                                                                                                                                                                     | PK `role_id`; unique `(tenant_id, name)` where `removed_at` is null; unique `(tenant_id, builtin)` where not null                           |
| `role_verbs`            | `role_id`, `verb`                                                                                                                                                                                                                                                  | PK `(role_id, verb)`; none for `admin`                                                                                                      |
| `automation_identities` | `identity_id`, `name`, `project_id` null, `created_by`, `created_at`, `removed_at` null                                                                                                                                                                            | PK `identity_id`; unique `(tenant_id, name)` where live                                                                                     |
| `grant_facts`           | `id`, `holder_kind` `user` or `identity`, `holder_id`, `project_id` null, `role_id` null to revoke, `set_at`, `set_by`                                                                                                                                             | `(tenant_id, holder_kind, holder_id, id)`, `(tenant_id, role_id)`                                                                           |
| `accountable_facts`     | `id`, `subject_kind`, `subject_id`, `project_id` null, `user_id`, `cause`, `set_at`, `act_id` null                                                                                                                                                                 | `(tenant_id, subject_kind, subject_id, id)`, `(tenant_id, user_id, id)`                                                                     |
| `acts`                  | `act_id`, `at`, `kind`, `verb` null, `project_id` null, `subject_kind`, `subject_id`, `subject_name`, `chunk_id` null, `user_id` null, `identity_id` null, `identity_name` null, `via`, `via_id` null, `via_name` null                                             | PK `act_id`; `(tenant_id, at, act_id)`, `(tenant_id, chunk_id, at, act_id)`, `(tenant_id, identity_id, at)`, `(tenant_id, via, via_id, at)` |
| `step_starts`           | `start_id`, `chunk_id`, `node_id`, `entered_by`: `<kind>:<id>` of the transition, migration, restart, or claim that began the visit, or `minted:<chunk_id>` for a hub step at the entry of a chunk that never moved, `user_id` null, `started_at`, `ended_at` null | PK `start_id`; unique `(tenant_id, chunk_id)` where `ended_at` is null                                                                      |
| `invitations`           | gains `role_id`, `project_id` null; `role` is read no more, and holds the built-in role, or `guest`, for the release before                                                                                                                                        |                                                                                                                                             |

`step_starts.user_id` is the person the start was judged for. It is null on every row written before the start check
exists, and nothing reads it as a person until then.

`grant_facts` follows today's `membership_facts`: the newest fact per `(holder, project_id)` is in force. The global
`membership_facts` stays, and answers only whether a person belongs to a tenant: its `role` keeps the tenant-wide
built-in role, or `guest`, for a hub rolled back to the release before. User ids carry no foreign key, since `operator`
is no user. `roles`, `grant_facts`, `role_verbs`, and the invitations are `reach: tenant`; the member and identity views
filter by area themselves. `automation_identities`, `accountable_facts`, and `acts` are `reach: project`, and
`step_starts` `reach: chunk`.

## Migration

```text
product:carry-over. PostgreSQL runs every pending revision in one transaction. SQLite commits each on its own, and a
crash can leave a table made and its rows not written, or the revision not stamped. So every step, up and down, looks at
what is there before it acts, and a run after a stop at any point ends as an unbroken one does. Backfills are set-based
SQL in batches and import no domain code.
1. Seed guest, contributor, admin from today's ROLE_PERMISSIONS, contributor gaining garden:triage.
2. For each membership in force: one grant_facts row, the same role at the tenant, its set_at and set_by kept.
   invitations.role_id from role.
3. The tenant's person = the member with the highest of admin, contributor, guest; then the one whose current unbroken
   membership began first; then the lowest user id. With no members: "operator".
4. Every chunk, finished ones included, and every cadence: one accountable_facts row, cause carried-over.
5. Among chunks not done, stopped, or deleted, a step_starts row for each one standing at a runner's node whose newest
   route is not released, and for each standing at a hub step that has had a turn since the chunk arrived there and
   since its route was last released. None for one at a gate, a node a person judges, which nobody claims, or waiting to land with no turn yet, though both keep
   their route. entered_by is the newest movement onto the node, or the claim when that came later, or the
   mint when neither exists; user_id is null.
6. In the columns that hold a username, write the id of the user it names. The revision lists those columns itself, the
   same list in both directions:
     chunk_stopped.stopped_by  chunk_completed.completed_by  chunk_deleted.deleted_by
     chunk_dependencies.declared_by, released_by  question_answers.answered_by  decision_resolutions.resolved_by
     requeues.requeued_by  chunk_restarts.restarted_by  chunk_pause_facts.set_by
     hosts.added_by  host_lifecycle_facts.set_by  host_token_revocations.revoked_by
     runner_registrations.added_by  runner_pause_facts.set_by  runner_lifecycle_facts.set_by
     runner_token_revocations.revoked_by  runner_local_pause_facts.set_by
     routine_lifecycle_facts.set_by  cadence_lifecycle_facts.set_by  scope_lifecycle_facts.set_by
   Every other tenant column that names a person holds a user id today and is not touched. auth_facts, the hub's own
   sign-in log, goes on holding usernames beside addresses and invitation ids. These values stay as they are: a user id; one that
   matches no user; the hub's own words, operator, fold, hub, system, migration, bootstrap, and runner-ceiling, even if a
   user has that name; and in the runner_* columns a name that a runner host in the tenant has too, since a host writes
   its own name there and nothing says which of them acted. A host's earlier names are not kept, so a row written under
   one that is also a username goes to that user, which is accepted.

downgrade: each revision drops what it added. Step 6's turns the ids in its listed columns back into usernames, except
   where the upgrade would leave that username alone, one of the hub's own words or a host's name: there the id stays,
   so upgrading again loses nobody.
```

A tenant created later is seeded with the three roles in the transaction that creates it.

```python
def adopt_operator_work(tenant: TenantId) -> None:    # product:no-sign-in
    # Everything whose person is "operator" is written carried-over to the person step 3 picks; with no members, nothing.
    # Runs for every open tenant at each boot under auth.mode = "oauth", and in the transaction that gives a tenant
    # its first member holding admin.
```
