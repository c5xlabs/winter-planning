# Records

New fields on the hub's tenant records: repository, forge, and work source. Each is nullable, and null is the code
default (`engineering:record-field-default`).

## Domain

```python
# hub/domain/config/repositories.py — RepositoryFields, RepositoryDraft, RepositoryEdit, ResolvedRepository,
# _LANDING_FIELDS, _DIFF_FIELDS; the same path park_timeout_hours and allow_no_ci take.
no_ci_grace_seconds: int | None   # > 0; None reads DEFAULT_NO_CI_GRACE_SECONDS = 600

# hub/domain/delivery/flows.py — LandingTerms captures it with the other landing terms on a visit's first turn,
# and stamp_terms copies it onto ResolvedRepository, so a change reaches the next visit, not one in flight.

# hub/domain/config/forges.py — ForgeFields
attempt_timeout_seconds: float | None      # > 0; None reads 30.0
retry_delays_seconds: tuple[float, ...] | None  # each >= 0, at most 5; None reads (1.0, 3.0); () means no retry
rate_reserve_watching_pct: int | None      # 0..100; None reads 20
rate_reserve_sweeping_pct: int | None      # 0..100 and >= watching; None reads 40

# hub/domain/config/work_sources.py — WorkSourceFields
held_for_seconds: int | None   # >= 0; None reads 300; 0 holds nothing
timeout_seconds: float | None  # > 0; None reads 30.0
```

### Where each is read

| Field                                             | Read by                                                                                                                                                                                          |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `no_ci_grace_seconds`                             | `hub/domain/actions/check_observations.py::eligibility(..., grace)`, called from `landing/checks.py::eligibility` with `repo.record`; the `missing_checks` text names the value in force         |
| `attempt_timeout_seconds`, `retry_delays_seconds` | `GitHubLanding._send` and `_attempt`, from `ForgeBinding`, which `ForgeRegistry._build_current` fills from the forge record; an edit moves `forge_revision` and rebuilds the adapter on next use |
| `rate_reserve_*_pct`                              | `ForgeBudgets._admits(key, priority)`, through `ReserveFor = Callable[[str], RateReserve]` looked up by `forge_id` on each admit                                                                 |
| `held_for_seconds`                                | `HeldReads.binding(adapter, source_id, held_for)` in `WorkSourceEntry.built`                                                                                                                     |
| `timeout_seconds`                                 | `GitHubWorkSource`, passed as the per-request timeout on each call; the tenant's shared `WorkSourceClient` keeps its own default                                                                 |

```python
# hub/forge/budget.py
@dataclass(frozen=True)
class RateReserve:
    watching_pct: int = 20   # WATCHING admitted while more than this share of the budget remains
    sweeping_pct: int = 40   # SWEEPING admitted while more than this share remains

def _admits(remaining: int, limit: int, priority: Priority, reserve: RateReserve) -> bool:
    # remaining * 100 > limit * pct, which equals today's remaining * 5 > limit (20) and > 2 * limit (40)
    ...
```

## Interfaces

Each field is added, in the same change:

- to the record's REST API (`hub/api/repositories.py`, `hub/api/forges.py`, `hub/api/work_sources.py`) and wire models
  (`wire/repository.py`, `wire/forge.py`, `wire/work_source.py`): optional on create, settable and clearable on patch,
  returned on read;
- to both config document versions' entry models (`wire/config.py`: the v2 entry and, where one exists, the v3 entry)
  and both export paths in `hub/api/config.py`, without bumping `DOCUMENT_VERSION`;
- to the record's CLI (`hub/cli/repo.py`, `hub/cli/forge.py`, `hub/cli/source.py`) as an optional option with a
  `--clear` form, as `--park-timeout` has;
- to the record's setup form in `web/projects/hub/src/app/setup/`.

The entry models forbid unknown fields and are returned by `GET /api/config/export`, so `blizzard:compat` flags each
added field. Each slice records the allowance in `contracts/compat/allowances.toml` and a change note, as
`RepositoryEntry.allow_no_ci` did.

## Data

```sql
ALTER TABLE repositories           ADD COLUMN no_ci_grace_seconds INTEGER NULL;
ALTER TABLE flow_submission_terms  ADD COLUMN no_ci_grace_seconds INTEGER NULL;  -- the visit's captured term
ALTER TABLE forges                 ADD COLUMN attempt_timeout_seconds REAL NULL;
ALTER TABLE forges                 ADD COLUMN retry_delays_seconds TEXT NULL;    -- JSON array of numbers
ALTER TABLE forges                 ADD COLUMN rate_reserve_watching_pct INTEGER NULL;
ALTER TABLE forges                 ADD COLUMN rate_reserve_sweeping_pct INTEGER NULL;
ALTER TABLE work_sources           ADD COLUMN held_for_seconds INTEGER NULL;
ALTER TABLE work_sources           ADD COLUMN timeout_seconds REAL NULL;
```

Each revision is nullable and walks back with `downgrade()`, so none is breaking under `docs/versioning.md`.
