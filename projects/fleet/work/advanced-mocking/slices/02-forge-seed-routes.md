---
name: forge-seed-routes
external: github:paul-gross/blizzard#2589
code:
  - blizzard-mock/src/blizzard_mock/forge/app.py::create_app
  - blizzard-mock/src/blizzard_mock/forge/domain/service.py::ForgeService
  - blizzard-mock/src/blizzard_mock/forge/domain/state.py::IWriteForgeState
  - blizzard-mock/src/blizzard_mock/forge/internal/state_store.py::InMemoryForgeState
  - blizzard-mock/src/blizzard_mock/forge/internal/git_backend.py::GitBackend
  - blizzard-mock/src/blizzard_mock/forge/domain/levers.py::LeverKind
---

# Mock forge seed routes

Builds the three routes of spec [Mock forge seed routes](../spec/fixture-format.md#mock-forge-seed-routes): the forge
side of `product:one-world`, and the one-request-per-batch forge writes `engineering:bulk-apply` needs. Nothing calls
them yet. The forge's state stays in memory here.

## Change

- `POST /_seed/repos` creates a repository in the forge's bare origins with the history it is given, oldest first. It
  answers `201` when it creates one, `200` when the repository exists with the same history, and `409` when the history
  differs, comparing each commit's message, author, and files in order and never its dates. With `check`, it writes
  nothing and answers the code it would.
- `POST /_seed/batch` takes `label`, `issue`, `comment`, and `pull` items in one request. An issue and a pull are keyed
  by their `key` and a label by `<repo>/<name>`; a comment has no key of its own, travels in its issue's request, and
  answers through its issue's result. An item whose seed key the forge holds is skipped, and its result still carries
  the number, and a pull's branch `head_sha`, that key holds, and maps in `differs` each field the forge holds otherwise
  to the value it holds, an issue's comments compared as one thread held as its comment count, and `at` never. With
  `check`, it writes nothing and answers each item as it would. Issues and pull requests take numbers from the
  repository's one shared counter.
- The forge writes each `/_seed/batch` request whole or not at all, a `pull`'s branch and commits included.
- A `pull` item writes its commits onto its branch in the bare origin from the head of `base`, and returns the branch's
  `head_sha`; a `merged` one is merged into `base` by the forge's own merge. `checks: pending` arms the `checks_pending`
  lever on that pull request, scoped by repository and number, with no expiry.
- `POST /_seed/reset` empties every issue, pull request, comment, label, check run, commit status, App installation and
  token, lever, and seed key, whoever made them; sets each repository's counter back so numbering starts at 1; and drops
  the forge's cache of opened repositories. It writes no git.
- The routes are mounted on the control plane beside `/_levers`. The GitHub-shaped routes are unchanged.

## Acceptance

- `/_seed/repos` answers `201` for a new repository, `200` for the same history with other dates, and `409` for a
  different history; the created history reads back through the forge's commit routes; sent with `check`, it answers the
  same codes and creates nothing (`blizzard-mock:unit-test-scoped`).
- Issues, comments, and labels from one `/_seed/batch` read back through the REST routes blizzard's work source calls; a
  second identical batch creates nothing and returns the same numbers and `head_sha`s.
- An issue held with another title, state, or thread, and a pull request held in another state, each answer `differs`
  mapping that field to the value the forge holds, and are left as held; a batch sent with `check` writes nothing, and
  its absent items answer `created`.
- A batch that fails partway leaves none of its items, a `pull`'s branch and commits included, and the same batch sent
  again creates them all, each issue with its whole thread.
- An open `pull` with `checks: pending` has its branch in the bare origin at the returned `head_sha` and reads
  `mergeable_state: blocked`; a `merged` one leaves its commits on `base` and reads merged.
- After `/_seed/reset`, none of the listed state remains, the next issue is number 1, a repository's origin minted again
  under the same name is read afresh, and the bare origins are untouched.
- `blizzard-mock:typecheck` and `blizzard-mock:lint` pass.

## Out of scope

- Keeping this state across a forge restart: `forge-store`.
