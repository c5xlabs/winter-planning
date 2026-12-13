# Named commands

## Domain

```python
# engineering:definition-scope; wire DTOs mirror these values, not ORM objects.
Scope = Literal["repository", "link", "workspace"]
Slug = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9_-]*$")]
Policy = Literal["always", "changed"]

class Definition(BaseModel, extra="forbid"):
    slug: Slug
    command: str                  # nonblank, NUL-free; preserve quoting and whitespace
    policy: Policy = "always"     # workspace accepts only always

class Effective(Definition):
    source: Scope
    overrides: bool              # link and same slug in base

class Collection(BaseModel):
    revision: int                # local collection only
    local: list[Definition]
    effective: list[Effective]   # ordered by slug
```

| Owner path after `/api`                             | Local key                 | Effective map         |
| --------------------------------------------------- | ------------------------- | --------------------- |
| `/repositories/{repository}`                        | repository ID             | local                 |
| `/projects/{project}/repository-links/{repository}` | project ID, repository ID | base updated by local |
| `/projects/{project}`                               | project ID                | local                 |

Use `PathRepository` and the project/link route resolvers, including former slugs. Resolve only active owners in the
request tenant. The link map replaces whole definitions by exact slug; a missing policy on a replacement means `always`.
Display `{repository.name}:{slug}` as one label; never parse it for lookup. Use stable IDs internally.

## Interfaces

| Method on `{owner}/checks` | Body                          | Success                                        |
| -------------------------- | ----------------------------- | ---------------------------------------------- |
| GET                        | —                             | 200 Collection                                 |
| POST                       | Definition                    | 201 Collection; create local even if inherited |
| PUT `/{slug}`              | Definition with matching slug | 200 Collection; replace local only             |
| DELETE `/{slug}`           | —                             | 200 Collection; remove local only              |

```text
GET: FLEET_VIEW; mutations: CONFIG_EDIT; reject runner principals on all four.
Mutations: If-Match: <local revision> required; response carries next revision.
application/problem+json: {type:"urn:blizzard:problem:<code>", title, status, detail, instance, field?, revision?}
Register each problem type and declare its operation/status pairs using the hub problem catalogue.
401/403 existing auth problems; 404 missing owner, cross-tenant or missing local definition
409 check-exists {field:"slug"} | stale-checks {revision:<current>}
422 invalid-check {field:"slug"|"command"|"policy"|"If-Match"}; malformed JSON uses normal request validation
```

```text
product:repository-checks / product:link-checks / product:workspace-checks
Setup → repository | project → Checks; project → repository link → Checks
  GET → slug | command (literal text) | policy | source | actions
  inherited → Override (POST); local → Edit (PUT, slug locked) / Remove (DELETE)
  override → Remove override (DELETE); Add → POST; hide policy for workspace
  validate Slug pattern before POST, show field error and suppress submission until valid
  success → replace collection; 409 → retain draft, reload rows before retry; 422 → inline field error
  no CONFIG_EDIT → read only; use generated OpenAPI client; refresh affected link views after base writes
```

## Data

| Hub Alembic additions to `repositories`, `project_repository_links`, `projects` | Definition                                                            |
| ------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `check_definitions`                                                             | Text NOT NULL DEFAULT `'[]'`, JSON array of Definition sorted by slug |
| `checks_revision`                                                               | Integer NOT NULL DEFAULT 0                                            |

```text
request door → existing config authoring lane → owning write repository in tenant transaction
  lock active owner; compare checks_revision; validate local mutation in domain
  UPDATE scoped by tenant, owner key and expected checks_revision; increment once; zero rows → stale
  return Collection from same transaction; never log command bodies
normal owner updates preserve both columns; soft retirement hides definitions; hard deletion drops them
read repository → one tenant-filtered join of project + active links + repositories (include project with zero links)
  decode errors → configuration failure, never []   # engineering:selection-snapshot
```

Down migration requires empty collections. Preserve existing owner revisions and independent edits to other fields.
