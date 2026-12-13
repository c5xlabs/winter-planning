# Connect work sources and landing repositories

## Interfaces

`product:projects-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer
for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub project get "$PROJECT" --tenant "$TENANT" --json
```

### `winter hub project base`

Set the branch PROJECT's chunks start from and land into in REPOSITORY (--branch), or clear it so the link inherits the
repository's base branch again (--inherit). Whether the branch exists is not checked. Setting the branch the link
already has writes nothing. Refused for a repository PROJECT does not link, or a name that is no git branch name.

```text
winter hub project base PROJECT REPOSITORY [--branch NAME] [--inherit] [--if-match REV] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--branch`: The link's own integration branch.
- `--inherit`: Clear the link's branch; it inherits the repository's.
- `--if-match`: Refuse the change unless it is still at this revision. Integer.

**HTTP:** `PATCH /api/projects/{project}/repository-links/{repository}`. Success: 200 · object with `base_branch`,
`effective_base_branch`, `linked`, `name`, `position`, `project_id`, `repository_id`, `revision`, `slug`.

**Result:** Require exactly one of `--branch` and `--inherit`. Inheritance sends `base_branch: null`.

### `winter hub project create`

Create project SLUG at revision 1, named NAME, else its slug. It draws work only from the built-in hub source until a
work source or repository is linked to it. Refused when SLUG is another project's current slug.

```text
winter hub project create SLUG [--name NAME] [--description DESCRIPTION] [--color NAME|#RRGGBB] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The project's display name; its slug when omitted.
- `--description`: What the project is for. Default: empty text.
- `--color`: The project's color on the board, by palette name or '#rrggbb' hex (quote the hex in a shell); the hub
  picks the least-used palette color when omitted.

**HTTP:** `POST /api/projects`. Success: 201 · object with `color`, `created_at`, `description`, `name`, `project_id`,
`revision`, `slug`.

### `winter hub project edit`

Change only the fields given on PROJECT; every other field keeps its value. A slug the project leaves keeps naming it
until another project takes it. A change that leaves every field as it is writes nothing and keeps the revision. Refused
when the new slug is another project's, or --if-match names a stale revision.

```text
winter hub project edit PROJECT [--slug SLUG] [--name NAME] [--description DESCRIPTION] \
  [--color NAME|#RRGGBB] [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--slug`: The new slug; the one it leaves keeps naming the project.
- `--name`: The new display name.
- `--description`: The new description.
- `--color`: The project's color on the board, by palette name or '#rrggbb' hex (quote the hex in a shell); the hub
  picks the least-used palette color when omitted.
- `--if-match`: Refuse the change unless it is still at this revision. Integer.

**HTTP:** `PATCH /api/projects/{project}`. Success: 200 · object with `color`, `created_at`, `description`, `name`,
`project_id`, `revision`, `slug`.

### `winter hub project get`

Resolve a project by ID, current slug or former slug. Show its identity, revision, linked work sources and repositories
in landing order. For each repository, show the rank or `unranked`, the effective branch and whether it is inherited or
overridden.

```text
winter hub project get PROJECT [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/projects/{project}` → `GET /api/projects/{project}/source-links` →
`GET /api/projects/{project}/repository-links`.

**Result:** In JSON, add `source_links` and `repository_links` arrays to the project object. Use `project_id` for later
ID-only calls. Failure of either link read fails the whole command.

### `winter hub project link`

Link PROJECT to one work source (--source) or one repository (--repository): work ingested from that source can belong
to PROJECT, and PROJECT's work can land in that repository. A retired record can be linked; a link already standing, and
the built-in hub source, change nothing; a link unlinked earlier is linked again.

```text
winter hub project link PROJECT [--source SOURCE] [--repository REPOSITORY] [--if-match REV] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--source`: A work source, by id or slug.
- `--repository`: A repository, by name.
- `--if-match`: Refuse the change unless it is still at this revision. Integer.

**HTTP:** `PUT /api/projects/{project}/source-links/{source}` or
`PUT /api/projects/{project}/repository-links/{repository}`.

**Result:** Choose exactly one of `--source` and `--repository`; send only the selected link request.

### `winter hub project list`

List the tenant's projects — slug, name, color, id, revision.

```text
winter hub project list [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/projects`. Success: 200 · object with `projects`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub project order`

Set PROJECT's whole landing order: REPOSITORIES, each by id or slug, land first to last, and every other repository
PROJECT links becomes unranked, landing after them by slug. Setting the order PROJECT already has writes nothing.
Refused for a repository PROJECT does not link.

```text
winter hub project order PROJECT REPOSITORY... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `REPOSITORY`: One or more, in order.

**HTTP:** `PUT /api/projects/{project}/landing-order`. Success: 200 · object with `repository_links`.

### `winter hub project position`

Move REPOSITORY in PROJECT's landing order: just after a ranked repository (--after), to the front (--first), or out of
the ranking (--unranked). Refused for a repository PROJECT does not link.

```text
winter hub project position PROJECT REPOSITORY [--after REPOSITORY] [--first] [--unranked] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--after`: Land just after this ranked repository.
- `--first`: Land before every other repository.
- `--unranked`: Rank it no longer; it lands by slug.

**HTTP:** `POST /api/projects/{project}/landing-order/position`. Success: 200 · object with `repository_links`.

**Result:** Choose exactly one of `--first`, `--after` and `--unranked`.

### `winter hub project unlink`

Unlink PROJECT from one work source (--source) or one repository (--repository): new work from that source no longer
goes to PROJECT, and PROJECT's work no longer lands in that repository. Unlinking an unlinked link changes nothing; link
it again to restore it. Refused for the built-in hub source, which every project draws from.

```text
winter hub project unlink PROJECT [--source SOURCE] [--repository REPOSITORY] [--if-match REV] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--source`: A work source, by id or slug.
- `--repository`: A repository, by name.
- `--if-match`: Refuse the change unless it is still at this revision. Integer.

**HTTP:** `POST /api/projects/{project}/source-links/{source}/retire` or
`POST /api/projects/{project}/repository-links/{repository}/retire`.

**Result:** Choose exactly one of `--source` and `--repository`; retire only that link.

### `winter hub source create`

Add work source SLUG at revision 1, named NAME, else its slug, on the forge --forge names. Refused when no --forge names
the forge, when SLUG is another source's current slug or `hub` (the built-in source's), when the provider and locator
are already taken — a retired source keeps its claim — or when the secret is missing or retired. The hub reads the
record on its next use of the source.

```text
winter hub source create SLUG [--name NAME] --provider PROVIDER --locator LOCATOR [--credential CREDENTIAL] \
  [--secret SECRET] [--forge FORGE] [--annotate|--no-annotate] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The source's display name; its slug when omitted.
- `--provider`: The provider the source reads items from, e.g. github.
- `--locator`: Where the items live; for github, owner/name.
- `--credential`: The credential the source acts with, by id or slug.
- `--secret`: Deprecated: the stored secret holding the provider credential — give --credential.
- `--forge`: The forge the source reads from, by id or slug.
- `--annotate / --no-annotate`: Whether the hub annotates items on the forge.

**HTTP:** `POST /api/work-sources`. Success: 201 · object including `credential_id`, `forge_id`, `work_source_id`,
`name`, `revision`, `slug`, `annotate`, `built_in`, `created_at`.

### `winter hub source edit`

Change only the fields given on SOURCE; every other field keeps its value. A slug the source leaves keeps naming it
until another source takes it. A change that leaves every field as it is writes nothing and keeps the revision. Refused
when the new slug is another source's or `hub`, when --if-match names a stale revision, and for the built-in hub source.

```text
winter hub source edit SOURCE [--slug SLUG] [--name NAME] [--provider PROVIDER] [--locator LOCATOR] \
  [--credential CREDENTIAL] [--secret SECRET] [--forge FORGE] [--annotate|--no-annotate] [--clear VALUE]... \
  [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--slug`: The new slug; the one it leaves keeps naming the source.
- `--name`: The new display name.
- `--provider`: The new provider.
- `--locator`: The new locator.
- `--credential`: The credential to act with, by id or slug.
- `--secret`: Deprecated: the new credential secret — give --credential.
- `--forge`: The forge to move the source to, by id or slug.
- `--annotate / --no-annotate`: Turn forge annotation on or off.
- `--clear`: Clear a field; repeatable. Clearing secret unsets it. Choose one of `secret`.
- `--if-match`: Refuse the change unless the source is still at this revision. Integer.

**HTTP:** `PATCH /api/work-sources/{source}`. Success: 200 · object including `credential_id`, `forge_id`,
`work_source_id`, `name`, `revision`, `slug`, `annotate`, `built_in`, `created_at`.

### `winter hub source enable`

Re-enable a retired SOURCE. Refused while its secret is retired.

```text
winter hub source enable SOURCE [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the source is still at this revision. Integer.

**HTTP:** `POST /api/work-sources/{source}/enable`. Success: 200 · object including `credential_id`, `forge_id`,
`work_source_id`, `name`, `revision`, `slug`, `annotate`, `built_in`, `created_at`.

### `winter hub source get`

Show SOURCE — named by its id, its slug, or a slug it has left — with its fields, revision, and who created it and when.

```text
winter hub source get SOURCE [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/work-sources/{source}`. Success: 200 · object including `credential_id`, `forge_id`,
`work_source_id`, `name`, `revision`, `slug`, `annotate`, `built_in`, `created_at`.

### `winter hub source list`

List the built-in hub source and every work source — slug, name, id, revision, state, provider, locator.

```text
winter hub source list [--include-retired] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--include-retired`: Also list retired sources.

**HTTP:** `GET /api/work-sources`. Success: 200 · object with `sources`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub source retire`

Retire SOURCE: it leaves the default list and keeps its provider and locator, so no other source takes them.

```text
winter hub source retire SOURCE [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the source is still at this revision. Integer.

**HTTP:** `POST /api/work-sources/{source}/retire`. Success: 200 · object including `credential_id`, `forge_id`,
`work_source_id`, `name`, `revision`, `slug`, `annotate`, `built_in`, `created_at`.

### `winter hub repo create`

Add repository SLUG at revision 1, named NAME, else its slug, on the forge --forge names. Needs --credential or the
deprecated --secret; both must name the same credential. Refused when no --forge names the forge, when SLUG is another
repository's current slug, when the forge, owner and repo are already taken — a retired repository keeps its claim —
when the secret is missing or retired, or when the forge cannot honour --policy. The hub resolves a chunk's commits
against the record on its next deliver.

```text
winter hub repo create SLUG [--name NAME] [--forge FORGE] --owner OWNER --repo REPO \
  --base-branch BASE_BRANCH [--credential CREDENTIAL] [--secret SECRET] [--policy POLICY] \
  [--park-timeout HOURS] [--allow-no-ci|--no-allow-no-ci] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--name`: The repository's display name; its slug when omitted.
- `--forge`: The forge the repository is on, by id or slug.
- `--owner`: The repository's owner on the forge.
- `--repo`: The repository's name on the forge.
- `--base-branch`: The branch work lands on.
- `--credential`: The credential the repository acts with, by id or slug.
- `--secret`: Deprecated: the stored secret holding the forge token, resolved to its credential — give --credential.
- `--policy`: How the repository's changes land: merge-on-checks (the default for a new repository).
- `--park-timeout`: How long a parked change may wait, in hours; only a parked repository takes one. Integer.
- `--allow-no-ci / --no-allow-no-ci`: Allow landing when CI is absent.

**HTTP:** `POST /api/repositories`. Success: 201 · object including `credential_id`, `forge_id`, `repository_id`,
`name`, `revision`, `slug`, `allow_no_ci`, `base_branch`, `created_at`.

### `winter hub repo edit`

Change only the fields given on REPOSITORY; every other field keeps its value. A slug the repository leaves keeps naming
it until another repository takes it. A change that leaves every field as it is writes nothing and keeps the revision.
Refused when the new slug is another repository's, a field is given both a value and --clear, or --if-match names a
stale revision.

```text
winter hub repo edit REPOSITORY [--slug SLUG] [--name NAME] [--forge FORGE] [--owner OWNER] [--repo REPO] \
  [--base-branch BASE_BRANCH] [--credential CREDENTIAL] [--secret SECRET] [--policy POLICY] \
  [--park-timeout HOURS] [--allow-no-ci|--no-allow-no-ci] [--clear VALUE]... [--if-match REV] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--slug`: The new slug; the one it leaves keeps naming the repository.
- `--name`: The new display name.
- `--forge`: The forge to move the repository to, by id or slug.
- `--owner`: The new owner.
- `--repo`: The new repository name on the forge.
- `--base-branch`: The new base branch.
- `--credential`: The credential to act with, by id or slug.
- `--secret`: Deprecated: the new forge-token secret — give --credential.
- `--policy`: How the repository's changes land: merge-on-checks (the default for a new repository).
- `--park-timeout`: How long a parked change may wait, in hours; only a parked repository takes one. Integer.
- `--allow-no-ci / --no-allow-no-ci`: Allow landing when CI is absent.
- `--clear`: Clear a field; repeatable. Clearing park-timeout sets it back to its default. Choose one of `park-timeout`.
- `--if-match`: Refuse the change unless the repository is still at this revision. Integer.

**HTTP:** `PATCH /api/repositories/{repository}`. Success: 200 · object including `credential_id`, `forge_id`,
`repository_id`, `name`, `revision`, `slug`, `allow_no_ci`, `base_branch`, `created_at`.

### `winter hub repo enable`

Re-enable a retired REPOSITORY. Refused while its secret is retired.

```text
winter hub repo enable REPOSITORY [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the repository is still at this revision. Integer.

**HTTP:** `POST /api/repositories/{repository}/enable`. Success: 200 · object including `credential_id`, `forge_id`,
`repository_id`, `name`, `revision`, `slug`, `allow_no_ci`, `base_branch`, `created_at`.

### `winter hub repo get`

Show REPOSITORY — named by its id, its slug, or a slug it has left — with its fields, revision, and who created it and
when.

```text
winter hub repo get REPOSITORY [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/repositories/{repository}`. Success: 200 · object including `credential_id`, `forge_id`,
`repository_id`, `name`, `revision`, `slug`, `allow_no_ci`, `base_branch`, `created_at`.

### `winter hub repo list`

List every repository — slug, name, id, revision, state, owner/repo, base branch.

```text
winter hub repo list [--include-retired] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--include-retired`: Also list retired repositories.

**HTTP:** `GET /api/repositories`. Success: 200 · object with `repositories`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub repo retire`

Retire REPOSITORY: it leaves the default list and keeps its coordinate, so no other repository takes it.

```text
winter hub repo retire REPOSITORY [--if-match REV] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--if-match`: Refuse the change unless the repository is still at this revision. Integer.

**HTTP:** `POST /api/repositories/{repository}/retire`. Success: 200 · object including `credential_id`, `forge_id`,
`repository_id`, `name`, `revision`, `slug`, `allow_no_ci`, `base_branch`, `created_at`.

## Flows

| Mutation          | JSON fields                                                                                                                                          |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Project create    | `slug`, `description` (default empty), optional `name` and `color`                                                                                   |
| Link / unlink     | No body. Select `source-links` or `repository-links` from the option.                                                                                |
| Order             | `repositories`: ordered array                                                                                                                        |
| Position          | `repository`, `after_repository` (null unless `--after`), `unranked` (true only for `--unranked`)                                                    |
| Source create     | `slug`, `provider`, `locator`, `secret` (default null), `annotate` (default false), optional `name`, `forge`, `credential`                           |
| Repository create | `slug`, `owner`, `repo`, `base_branch`; optional `name`, `forge`, `credential`, `secret_name`, `landing_policy`, `park_timeout_hours`, `allow_no_ci` |

On create and edit map repository `--secret`, `--policy`, `--park-timeout` to `secret_name`, `landing_policy`,
`park_timeout_hours`. Edits include explicit false values. Clear a source secret or repository timeout with null. Enable
and retire send no body. `--include-retired` adds `include_retired=true` to the list query. Source and repository
create/edit print each `warnings[].message` as `warning: MESSAGE` on stderr even with JSON.

Reject an edit that sets no fields. Repository and source edits cannot set and clear the same key. When supplied,
`--if-match REV` sends the revision as `If-Match`. If it is stale, surface the conflict without a second write.

Use the returned stable project ID across renames. An edit includes only supplied fields. A link addresses exactly one
source or repository. Clearing a base branch restores inheritance; removing the link prevents new work from using it.
Send the complete landing order once rather than moving each repository.
