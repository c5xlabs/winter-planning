# Component version management spec

## System

```mermaid
flowchart TD
    main["winter: main.rs / Host"] --> cli["cli.rs: classify, replies"]
    main --> manage["winter-platform: versions"]
    manage --> select["dispatch::resolve / selection::Search"]
    manage --> defaults["UserDefaults → HostUserDefaults"]
    manage --> local["CacheView / Retirement → HostVersionCache"]
    manage --> install["VersionCache::install → HostVersionCache"]
    manage --> catalog["ReleaseCatalog → GitHubReleases"]
    install --> source["ReleaseSource → GitHubReleases"]
    manage --> handoff["dispatch::prepare → Process::replace"]
    defaults --> config["XDG config: winter/config.toml"]
    select --> config
    local --> cache["XDG cache: winter/versions"]
    install --> cache
    catalog --> api["GitHub REST API"]
    source --> assets["GitHub release assets and tag lookup"]
```

| Binding                                    | Contract                                                                                                                                   | Limits                                                                                                      |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| Role, executable, repository, build target | [Installer system](../../delivered/component-install/spec.md#system)                                                                       | One compile-time target per invocation                                                                      |
| Exact acquisition                          | [Installer domain](../../delivered/component-install/spec.md#domain) and [cache protocol](../../delivered/component-install/spec.md#flows) | `Limits::DEFAULT`, including 300 s lock wait                                                                |
| Catalog                                    | [Release source](../../delivered/component-install/spec.md#release-source) plus the collection below                                       | 10 s resolution/connect, 30 s read stall, five redirects; 100 pages of 100 releases, 8 MiB decoded per page |
| Local coordination                         | Linux and macOS advisory `flock`, close-on-exec descriptors and same-directory rename                                                      | 300 s per lock with 100 ms polls, monotonic clock; injectable as installer `Limits`                         |
| Replacement                                | [Shim handoff](../../delivered/launcher-shim/spec.md#interfaces)                                                                           | Handoff `1`; no child supervisor                                                                            |

### Ownership

`decision:component-version-management/launcher-effects` changes the shim's modern no-write rule only in orchestration.

| Owner in `winter`                          | Contract change                                                                                                                               |
| ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `crates/platform/src/cli.rs`, `capture.rs` | Registered commands, prefix parsing, raw `run` tail, help, `Reply` bytes and exits; derive access from captured inputs                        |
| `crates/cli/src/main.rs`                   | Capture once, wire `Host`, choose offline or online dependencies, write replies and pre-exec notices, invoke replacement through `Announcing` |
| `crates/platform/src/versions.rs`          | Use cases, request and outcome types, narrow ports, pure eligibility, comparison and protection rules                                         |
| `versions/defaults.rs`                     | `HostUserDefaults`: lock, reread, edit and atomically publish user TOML                                                                       |
| `selection.rs`, `dispatch.rs`              | Existing exact parser and selection search, reusable read view, source-aware diagnostics, one manifest validator and `ExecRequest` builder    |
| `install.rs`, `install/cache.rs`           | Existing exact install; cache inspection, executable check, entry guards and retirement on `HostVersionCache`                                 |
| `install/github.rs`                        | `GitHubReleases` implements catalog and exact source; private JSON types, paging and existing HTTP policy                                     |
| `lib.rs`                                   | Explicit re-exports of request types, use cases, ports, adapters and renderers needed by the binary or harness                                |
| `crates/test-harness`                      | Extend the install fixture and process fixture under `engineering:version-fixtures`; no production dependency on either                       |

```toml
# crates/platform/Cargo.toml additions; update Cargo.lock and generated third-party notices.
serde = { version = "1", features = ["derive"] }
serde_json = "1"
toml_edit = { version = "0.25", default-features = false, features = ["parse", "display"] }
```

The four-package allowlist stays unchanged. The new port owners, write boundaries and route effects belong in
`context/architecture/{structure,changes}.md` and `context/tooling/development.md`; isolation and command coverage
belong in `context/standards/testing.md` and `context/verification/{matrix,exercises}.md`.

### Compatibility and rollout

`decision:component-version-management/launcher-rollout` binds the executable. Release boundaries follow
`engineering:release-versions`; note kinds and upgrade instructions follow `winter/changes/README.md`.

| Surface              | Compatibility contract                                                                                                                                                                                                                                                 |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Linked cache entries | A `deprecated` note in an earlier stable release covers symlinks below the cache root. While deprecated, linked entries remain usable. `winter:manual-cache-upgrade` checks the released note against the stable tag and exercises the migration in an isolated cache. |
| Entry validation     | Install and ordinary CLI execution agree on the stricter check. Breaking `changed` note: move a linked or unusable entry aside and reinstall the exact release in a real directory. No schema or handoff change.                                                       |
| Automatic setup      | Breaking `changed` note: scripts requiring cached-only dispatch use `--offline` or `WINTER_OFFLINE=1`. The offline miss retains the expected target directory for the manual target probe. The library's cached-only facade remains available.                         |
| Commands             | Each registered form has a handler, help, error rendering and a change note. Recovery hints name available commands only.                                                                                                                                              |

### Host and fixture bindings

| Boundary                              | Contract                                                                                                                                                                                                                                          |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `main.rs::modern`                     | Replace the direct call to `run_dispatch` with managed preparation. Keep the shim's cached-only facade for existing callers. Both ordinary invocation and `Management::Run` use the same `Prepared` handoff.                                      |
| `Host.releases`                       | Construct the installer's lazy client from the captured snapshot only on online routes that need it. Bind its two capabilities separately. Offline exact install receives a refusing source; offline discovery receives no catalog.               |
| `crates/test-harness/src/dispatch.rs` | `write_cached_component` copies the process fixture as an executable regular file for valid modern entries. Keep symlinks for deliberate refusal cases and existing legacy fixtures.                                                              |
| `RuntimeFixture`                      | Use the isolated invocation tree and ancestor-selection guard. Supply `WINTER_OFFLINE=1` for existing no-selection and not-cached refusals, including `explicit_groups_never_fall_back_to_python`. Preserve the no-Python and no-PATH assertions. |
| Online invocation                     | Set `WINTER_RELEASE_API_URL` and `WINTER_RELEASE_DOWNLOAD_URL` to the loopback source, clear ambient credentials and proxy settings, and opt in only to fixture inputs. A non-fixture address cannot be a fallback.                               |
| Contention and interruption           | Use the harness `start` handle and process-owned locks. A held fixture response gates the download; injected adapters gate rename and sync fault cases. No production flag or environment variable controls these barriers.                       |

```text
adapter interruption (test-only): isolated process → real adapter → barrier just before or after rename
  parent waits for signal → terminate holder → fresh caller observes published paths and recovery
competing commands: built CLI processes → loopback response gates and process-owned locks
injected I/O failures: adapter doubles, separate from process death
```

## Domain

```rust
// Contract excerpts. Role, Version, DispatchEnv, Selection, ConfigFiles, ExecRequest: shim.
// Release, VersionCache, ReleaseSource, InstallOutcome, InstallError: installer.
enum Wanted { Exact(Version), Latest }              // never write an alias to disk
enum InstallTarget { SelectedRoles, Effective(Role), Named(Role, Wanted) }
enum DefaultChange { Set(Wanted), Clear }
enum Management {
    Use(Role, DefaultChange),
    Update { role: Option<Role>, check: bool },    // product:component-update
    List { role: Option<Role>, available: bool },
    Current,
    Which(Role),
    Run { role: Role, version: Version, args: Vec<OsString> },
    Uninstall(Role, Version),
}
// Request::Install carries InstallTarget. Keep the installer's InstallRequest for the literal exact branch only.
// Request::Manage carries Management.
// Route::Modern(DispatchRequest) stays the ordinary invocation.
enum Access<'a> {
    Offline,
    Online { catalog: &'a dyn ReleaseCatalog, source: &'a dyn ReleaseSource },
}
struct Published { version: Version, prerelease: bool }
struct RoleView {
    effective: Result<Option<Selection>, DispatchError>,
    default: Result<Option<Version>, DispatchError>,
}
enum Entry { Absent, Ready(PathBuf), Invalid(EntryFault) }
enum EntryFault { Manifest(String), Handoff(u32), Executable(PathBuf), UnsafePath(PathBuf) }
enum Change { First(Version), Set(Version), Clear, Upgrade(Version) }
struct Edit { role: Role, expected: Option<Version>, change: Change }
enum Saved { Published(Publication), FirstLost(Selection) }
enum Removed { Absent, Detached, CleanupPending(PathBuf, std::io::Error) }
struct Prepared {
    exec: ExecRequest,
    selection: Selection,
    held: Box<dyn HeldEntry>,
    notice: Option<Reply>,
}

struct CatalogError { repository: &'static str, page: u32, cause: CatalogFault }
enum CatalogFault {
    Source(SourceError), RepositoryUnavailable, InvalidPage, Limit, ConflictingTag(Version),
}
enum DiscoveryError { OfflineCatalog, NoStable, Catalog(CatalogError) } // caller supplies role and target
enum CacheError {
    Missing, Invalid(EntryFault), Changed, Busy(PathBuf), Io(PathBuf, std::io::Error),
}
enum DefaultError {
    Invalid(DispatchError), UnsafePath(PathBuf), Stale, Busy(PathBuf),
    Io(PathBuf, std::io::Error),
}
enum Publication { Unchanged, Committed, CommittedWithWarning(PathBuf, std::io::Error) }
```

```rust
// The platform owns these interfaces. Adapters map transport and filesystem failures at the boundary.
trait ReleaseCatalog {
    fn releases(&self, role: Role, target: &'static str) -> Result<Vec<Published>, CatalogError>;
}
trait CacheView {
    fn versions(&self, home: &Path, role: Role, target: &'static str) -> Result<Vec<Version>, CacheError>;
    fn inspect(&self, home: &Path, release: &Release) -> Result<Entry, CacheError>;
    fn hold(&self, home: &Path, release: &Release) -> Result<Box<dyn HeldEntry>, CacheError>;
}
trait HeldEntry {
    fn release(&self) -> &Release;
    fn executable(&self) -> &Path;
    fn manifest(&self) -> &dyn ConfigFiles; // only the entry's manifest, read under this guard
}
trait Retirement {
    fn begin(&self, home: &Path, release: &Release) -> Result<Box<dyn Removal>, CacheError>;
}
trait Removal {
    fn detach(&mut self) -> Result<Publication, CacheError>; // Unchanged: absent
    fn finish(self: Box<Self>) -> Result<Removed, CacheError>;
}
trait UserDefaults {
    fn lock(&self, config_home: &Path) -> Result<Box<dyn LockedDefaults>, DefaultError>;
}
trait LockedDefaults {
    // Reread the user file relative to the locked directory; reject invalid targets, preserve original bytes.
    fn read(&self) -> Result<Option<Vec<u8>>, DefaultError>;
    fn store(&mut self, role: Role, expected: Option<&Version>, next: Option<&Version>)
        -> Result<Publication, DefaultError>; // only pre-commit failures are Err
}
```

`Host` binds the read, install and retirement ports to one cache adapter and the online ports to one lazy release
client. Read use cases take only `ConfigFiles`, `CacheView` and, for `--available` or `--check`, a catalog. The use case
owns `LocalCommit`: keep the entry or removal guard and the locked defaults alive through the protected action below.
Only adapters hold OS handles. Dropping a guard releases it.

```text
engineering:selection-view
  ViewFiles(ConfigFiles) memoizes bytes, NotFound and read errors by path for one observation.
  Share one view across all roles of a read report, selected install or initial update plan.
  Never reuse the selection snapshot for a post-download manifest check or a commit.
  effective(role) = dispatch::resolve(role, env, view); only NoSelection → None
  default(role)   = Search::new(view, role).user_default(config_home) → version or None
  RoleView        = both through the same view; never infer the default from the winner
  current, which, effective or latest install, ordinary launch → effective only; retain normal short circuit
  list local, use, removal, update → both; protected actions always build a fresh view after locking
  locked view → seed the user-config path with LockedDefaults::read; abort on either RoleView error
  list available → catalog and cache only
  exact install and one-off run → neither

engineering:catalog-completeness
  Version::parse is the only exact constructor, including for cache directory names.
  key(core) = [(decimal digit count, digit bytes) for each of major, minor, patch]
  compare cores lexicographically; equal core: stable > prerelease
  prerelease order: dot identifiers, numeric before text, numeric by magnitude, text by ASCII;
                    shorter equal prefix first; raw version bytes break equal-rank ties
  latest = maximum non-prerelease; empty candidate set → DiscoveryError::NoStable
  update = latest only when strictly greater than the default (engineering:role-updates)
  compare an exact default by its own version string, never by a catalog flag or its presence in the catalog
```

## Interfaces

### Command grammar

```text
winter [-v | --verbose | --offline]... <command>
  <role> [<native-arg>...]
  install [<role> [<version> | latest]]
  use <role> (<version> | latest | --clear)
  update [<role>] [--check]
  list [<role> [--available]]
  current
  which <role>
  run <role> <version> -- [<native-arg>...]
  uninstall <role> <version>

<role> = workspace | hub | runner
<version> = Version::parse input without a leading v
```

| Parser boundary   | Mapping                                                                                                                                                                                                                           |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `classify_with`   | Consume the leading platform flags in either order after the existing source-override check. Track `offline` independently of `verbose`. Never scan a component tail for flags.                                                   |
| `select_route`    | Extend `install`; register management commands with clap before the generic subcommand arm. No name overlaps `LEGACY_COMMANDS`. Preserve opaque legacy-prefix routing and reject `--winter=PATH` on modern and management routes. |
| `run`             | Split at the first literal `--` after the command. Parse only the prefix; require the delimiter except for command help. Preserve every subsequent `OsString`, including another `--`, `--help` or `--offline`.                   |
| Controls          | Root help lists commands and the flag. Each registered command has `--help`. Platform help, version and usage errors have no host effects. `winter workspace --help` remains a component invocation.                              |
| Usage errors      | Unknown role, extra argument, missing required argument, bad exact version, misplaced alias, `--local`, `--force`, or `--available` without a role → `2`.                                                                         |
| Legacy and sample | Preserve existing handlers and their native tails. Strip the leading launcher-only offline flag before forwarding; it governs only launcher release access, not the component's own network traffic.                              |

```text
capture (engineering:release-access, product:offline-components)
  snapshot once → xdg_homes(snapshot); target = TARGET
  no cwd needed for named exact install; all other version routes capture cwd once
  flag present or WINTER_OFFLINE exactly "1" → Offline, do not construct GitHubReleases
  otherwise unset, empty or "0" → Online; any other value → invalid setting, no lookup
  flag present wins even with "0" or a malformed value; no synthesized environment variable on handoff
  platform help, version, usage errors, legacy and sample bypass release access entirely
```

### Repository and cache binding

Use the [installer's rehearsal interface](../../delivered/component-install/spec.md#interfaces) and
[cache layout](../../delivered/component-install/spec.md#data). The parsed request determines eligibility, never
`InstallScope` or a version produced by resolution.

```text
after access validation and xdg_homes, before source construction, selection or cache lookup:
  base = homes.cache_home
  Request::Install(Named(role, Exact(v))) only:
    original = InstallRequest { release: Some((role, v)) }
    ReleaseFork::for_request(&original, &snapshot)
      Err(error) → invalid_release_repo_reply(error, v), exit 1 even offline; never echo raw input
      Some(fork) → home = fork.cache_home(base); retain fork for source and rehearsal_reply
      None       → home = base; no fork
  every other route → home = base; no fork; never read an override value

  offline → no client; explicit install uses refusing source with the chosen home
  online exact install → host.releases(snapshot, fork.as_ref()); no catalog, no repository fallback
  other online acquisition or discovery → host.releases(snapshot, None) when needed
```

`XDG_CACHE_HOME` explicitly set to the reported rehearsal home exposes that tree as the caller's cache. No route
searches other homes or infers a remote repository from the path. To try a fork without fetching an official build on a
miss, run `winter --offline run <role> <version> -- <args>` with that home. Use the original base for another fork
install.

### Release collection

```http
GET /repos/{owner}/{repo}/releases?per_page=100&page=1
Accept: application/vnd.github+json
User-Agent: winter/{CliIdentity.version}
```

```json
[
  {
    "tag_name": "v1.10.0",
    "draft": false,
    "prerelease": false,
    "assets": [
      {"name": "winter-hub-aarch64-apple-darwin.tar.xz", "state": "uploaded"},
      {"name": "winter-hub-aarch64-apple-darwin.tar.xz.sha256", "state": "uploaded"}
    ]
  }
]
```

| Response or input           | `GitHubReleases::releases` under `decision:component-version-management/release-catalog`                                                                                                                                                                                               |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| API base and authentication | Use the [installer's captured inputs](../../delivered/component-install/spec.md#domain) and [API request rules](../../delivered/component-install/spec.md#release-source), including one unauthenticated retry on token rejection. Never forward credentials to a redirect or fixture. |
| `200`                       | Decode a bounded JSON array of at most 100 items. Require the fields shown, ignore unknown keys. Process one page at a time. Keep only version and prerelease status per matching archive.                                                                                             |
| Pagination                  | Start at 1. On `Link` with `rel="next"` increment the page on the original fixed collection URL. Never request a URL supplied in the response body or `Link`. Without next, finish. Reject malformed pagination, empty nonterminal pages and a next link on page 100.                  |
| Eligibility                 | Skip drafts, tags other than `v` plus a valid exact version, and rows without the role's exact `{executable}-{target}.tar.xz` in `uploaded` state. The checksum is checked by exact acquisition, not by ranking.                                                                       |
| Prereleases                 | `prerelease` true **or** version has a suffix excludes a row from stable candidates. Retain it for available listings.                                                                                                                                                                 |
| Duplicates                  | Deduplicate matching versions with identical classification. Conflicting classifications fail the traversal. A traversal is one observation, not a snapshot across concurrent GitHub edits.                                                                                            |
| Failures                    | `404` → repository unavailable; rate limit, non-`200`, timeout, TLS and redirect errors → source failure; invalid JSON, missing fields or a bound exceeded → catalog error naming the repository and page. Discard all partial results.                                                |

Use the [official role table](../../delivered/component-install/spec.md#system) for the collection and catalog
diagnostics on every page. Fetch assets only through the
[exact source](../../delivered/component-install/spec.md#release-source). Never retry discovery with a lower candidate
after an install failure. Catalog results live for one invocation only. Count bytes before JSON parsing; read at most
the decoded page limit plus one byte. Reject a next link whose `page` is not the next integer or that disagrees with
another next link. Only the original request builder constructs subsequent URLs.

### Replies and exits

```text
# Invocation after "winter" on the left; stdout on the right. Role::ALL order, versions descending.
install workspace latest    workspace 1.10.0 fetched
use workspace 1.10.0        workspace default 1.10.0
use workspace --clear       workspace default cleared
update --check              workspace 1.9.0 -> 1.10.0 available
update hub --check          hub 2.1.0-rc.1 latest-stable 2.0.0 up-to-date
update runner --check       runner 2.0.0 latest-stable 2.0.0 up-to-date
update                      workspace 1.9.0 -> 1.10.0 updated
update                      hub 2.0.0 up-to-date
update runner               runner no-default
list workspace              workspace 1.10.0 installed default
                            workspace 1.9.0 installed selected pin /work/.winter/config.toml
list hub --available        hub 2.1.0-rc.1 prerelease
                            hub 2.0.0 stable installed
current                     workspace 1.9.0 pin /work/.winter/config.toml installed
                            hub 2.0.0 default /home/me/.config/winter/config.toml missing
                            runner - unselected (first online run resolves latest stable)
which workspace             /home/me/.cache/winter/versions/workspace/1.9.0/aarch64-apple-darwin/winter-workspace
uninstall workspace 1.8.0   workspace 1.8.0 removed
uninstall workspace 1.7.0   workspace 1.7.0 already-absent
```

| Case                                                                                                  | stdout                                                                                                            | stderr                                                                        | Exit                    |
| ----------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | ----------------------- |
| Completed management command                                                                          | Outcome lines above, LF terminated                                                                                | Local override or committed-write warning as below, otherwise empty           | `0`                     |
| `which`                                                                                               | Native absolute path bytes and LF, no lossy conversion or decoration                                              | Empty                                                                         | `0`                     |
| Selected but missing or unselected in `current` or local `list`                                       | State row, including source for a missing selection                                                               | Empty                                                                         | `0`                     |
| `install`                                                                                             | [Installer outcome lines](../../delivered/component-install/spec.md#interfaces); version `-` if resolution failed | Existing diagnostics plus discovery, offline and selection notices below      | Installer exits         |
| Failed management operation, including `which`                                                        | No path or success for a failed role; retain other roles' rows                                                    | `winter: cannot <action> <role> [<version>]: <cause>` per failure             | `1`                     |
| Invalid offline setting                                                                               | Empty                                                                                                             | `winter: invalid WINTER_OFFLINE; use 0 or 1`                                  | `2`                     |
| Input capture failure                                                                                 | Empty                                                                                                             | Existing capture renderer with command or group                               | `126`                   |
| Dispatch or `run`: absent selection or uncached release offline                                       | Empty                                                                                                             | `winter: cannot run <role>: ...` with recovery below                          | `127`                   |
| Dispatch or `run`: bad configuration, unusable entry, discovery, install, save or replacement failure | Empty                                                                                                             | `winter: cannot run <role>: ...` with source when known and underlying reason | `126`                   |
| First default saved, before exec                                                                      | Empty                                                                                                             | `winter: saved <role> <version> as your default`                              | Replacement owns status |
| Diagnostic or reply write fails                                                                       | Existing `unwritten` / `write_reply` handling                                                                     | No replacement after a failed notice                                          | `1`                     |

```text
notices on stderr, separate from outcome rows
  install <role> latest when a different version is selected (including a user default):
    winter: installed <role> <new>; <selected> still selected by <source> <file>
  successful use (including --clear and an unchanged value) or applied update under a local override:
    winter: <role> <selected> still selected by <pin|directory> <file>
  cache publication → preserve the installer's fetch warning with role, version and cause
  default or removal rename followed by a directory sync error:
    winter: <path> changed but durability is uncertain: <cause>

cause / recovery suffixes
  offline, missing    → retry online without --offline or WINTER_OFFLINE; substitute the exact role and version
    ordinary          → reuse the installer's NotCached command from the captured snapshot
                          matching key present → `env -u <key> winter install <role> <version>`
                          otherwise            → `winter install <role> <version>`
                          only the renderer checks key presence; never validate or echo the value
    rehearsal         → `winter install <role> <version>` with matching override and original base cache home
                          retain the rehearsal source line; never strip the fork key
  offline, unselected → select an installed version with `winter use <role> <version>`
  offline, catalog    → release information requires online access; omit --offline and unset WINTER_OFFLINE
  no stable           → no stable <role> release for <target>; inspect `winter list <role> --available`
  protected           → list each protecting source; default: `winter use <role> --clear`; local: edit <file>
  stale               → <role> default changed; inspect `winter list <role>` and retry
  busy                → name the entry or configuration and elapsed lock limit; retry
  invalid entry       → name path and reason; repair the entry or remove it after clearing its selections
  catalog failure     → repository, page and status, bound or cause; rate limit names GITHUB_TOKEN, never its value
```

## Flows

### Exact installation and launch

```text
resolve wanted(role, request)                          # decision:component-version-management/install-scope
  Exact(v)            → v
  Latest              → online catalog → latest; offline → offline catalog error
  Effective           → effective(role) or, only on NoSelection, Latest
  invalid selection   → return the resolver error, never reinterpret as NoSelection

install:
  named exact         → run_install(Release(role,v)) with the source and home bound from the original request
  SelectedRoles       → run_install(Selected(env)) with ViewFiles; preserve per-role errors and no-selection reply
  Effective or Latest → observe effective once; fail on invalid config; resolve wanted → run_install(Release(role,v))
                        keep the official binding; never re-enter the named exact request handler
                        retain observed selection for the explicit latest notice
  resolution failure  → one failed RoleResult, version None; use Config or new InstallFailure::Discovery
                        carrying the role, target and DiscoveryError
  offline             → supply a refusing ReleaseSource for every install scope
                        checksum/download → new SourceError::Offline, before any cache creation
                        render this as offline missing for that release, not a network failure
  all forms           → use the strengthened entry check below, including on an installer cache hit
  render rehearsal_reply(fork, home, report) for a bound fork on success or failure, else install_reply(report)
  no default edit, no launch

ensure_ready(release, source: Option<&dyn ReleaseSource>): # engineering:checked-handoff
  exact-only callers supply the source alone; None means offline, no catalog needed
  inspect → Ready: hold and revalidate
          → Invalid or read error: fail
          → Absent + Offline: missing
          → Absent + Online: VersionCache::install(exact, cache_home, source) → hold and revalidate
  Fetched { sync_warning: Some(error) } → append (release, error) to this role's warnings before hold
  return HeldEntry; losing the entry between inspection and hold → changed, retry diagnostic
  carry warnings alongside success or failure, including across FirstLost and later default or launch errors
  render once in acquisition order before subsequent notices or errors; a warning alone does not change status
```

```mermaid
sequenceDiagram
    participant C as CLI
    participant V as versions
    participant S as Selection
    participant R as Catalog / exact installer
    participant D as User defaults
    participant P as Process
    C->>V: modern(role, args) or run(role, version, args)
    alt Ordinary group
        V->>S: resolve
        opt NoSelection and online
            V->>R: latest stable for role and target
        end
    else One-off
        V->>V: use explicit exact version
    end
    opt Absent and online
        V->>R: install exact version
    end
    V->>V: hold validated entry
    opt Ordinary group without selection
        V->>D: LocalCommit(First)
        D-->>V: saved or competing selection
    end
    V-->>C: prepared handoff with guard and optional notice, or failure
    C->>C: flush notice if present
    C->>P: replace once on success only
```

```text
ordinary → selected: ensure_ready for original Selection; invalid: stop; NoSelection + Offline: unselected hint
  NoSelection + Online → perform First once, using the one latest result and entry guard from that flow
  First saved → Selection { role, version: candidate, source: UserDefault { file: user_config_path } }
  FirstLost → use the winner's Selection and guard; no saved-default notice
one-off → SelectionSource::Argument, exact version passed directly to ensure_ready, bypass all selection reads
both:
  extend SelectionSource::file() to Option<&Path>; Argument has no fictitious config path
  source display: "command line" for Argument, otherwise actual file
  require held.release() matches selection and target; prepare under guard through dispatch::prepare
  require executable == held.executable(); on mismatch drop guard, report changed, never replace
  return Prepared { exec: ExecRequest, selection, held, notice: Option<Reply> }  # combine warnings and save notice
  drop all write guards before the notice; hold entry through Announcing::replace
  notice and verbose diagnostics → stderr only; no install report on a launch
  preserve shim handoff including WINTER_INVOKED_AS="winter <role>" for run
  exec success → CLOEXEC releases guard; exec error → drop guard, render Replacement
  no rollback of committed default on notice, exec or component failure (product:first-run-install)
```

### Default changes

```text
use, first run, update                                  # engineering:default-publication
  First uses the original NoSelection. For use and update read RoleView before discovery.
  For update all, collect the initial views of all roles before processing the first one.
  Invalid required input → fail only affected role; never treat an error as an absent default.
  First: expected = None; candidate = latest
  Set: expected = observed default; candidate = requested exact or latest
  Clear: expected = observed default; no candidate
  Upgrade: expected = initial default for this role; skip unset; compare against latest
    no default for named role → "<role> no-default", success, no lookup
    no configured defaults in all-role command and no error → "no defaults configured", success, no lookup
    configured but offline → offline catalog error; no stable candidate → NoStable; do not mutate
    --check → output default and latest with available or up-to-date, no acquisition or edit
    latest <= expected → reread default; if changed, fail stale; otherwise up-to-date
    latest > expected → candidate = latest
  for each candidate: ensure_ready outside the config lock, retain its entry guard
  LocalCommit(edit):
    lock user defaults → fresh locked RoleView; reject read errors before comparing values
    First and now selected → FirstLost(winner), no write
    different default than expected → stale, no write
    for a non-clear edit require held.release() == (role, candidate, target)
    otherwise store(role, expected, candidate or None); report overriding local source from fresh view
    pre-commit failure → stop this role before launch; leave the verified release cached
    Published(CommittedWithWarning) → append durability warning, never report a rejected edit
    release config lock on every exit
  FirstLost → release both guards before ensure_ready(winner); launch once, no second default edit
  other stale outcomes → fail this role, keep any verified cache entry (product:component-default, product:component-update)
  update all: repeat independently in Role::ALL order; skip unset roles; no locks across roles; any failure → exit 1
```

### Inspection and removal

```text
current      → one effective result per role; inspect selected entries only
               invalid selection → "<role> - invalid", diagnostic naming file, continue with aggregate failure
list local   → union of enumerated target entries, effective version and default per requested role
               inspect each once; attach selected source and default flags independently
               no selection → unselected row even if other versions exist
               no installed entries → explicit "none installed"
list remote  → catalog for one role; annotate by local inspection; empty → "none available"
which        → effective → hold → absolute executable bytes → drop; path is an observation, not a lease
               unselected, missing, invalid or unreadable → stderr only, exit 1; no first-run path
all reports  → sources pin | directory | default plus file path; failures do not suppress other roles
               invalid entry → invalid row for inventory/current, diagnostic and aggregate failure

uninstall(role, version)                                 # engineering:cache-retirement
  Retirement::begin → target publication lock, then exclusive entry guard if present
  LocalCommit(remove): lock user defaults → fresh locked RoleView
    read error → refuse; compare exact request to both effective and default
    protected by either → refuse even if entry is absent
    unprotected → detach by rename or return absent; retain any committed-write warning
  drop defaults guard; finish detached cleanup under target lock; release remaining guards
  absent → already-absent (product:remove-component-version)
  cleanup failure → report "removed; cleanup pending at <path>", exit 1; never restore a partial tree
```

## Data

### User defaults

```toml
# <config_home>/winter/config.toml — existing decision:launcher-shim/version-selection
[versions]
workspace = "1.10.0"
hub = "2.0.0"
```

| Operation  | Filesystem contract under `decision:component-version-management/local-commit`                                                                                                                                                                                                               |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Coordinate | Under the absolute `xdg_homes` config root, open/create `winter/` privately and lock persistent `config.toml.lock` exclusively. Never truncate or unlink the lock. Only mutation paths may create it.                                                                                        |
| Read       | Open relative to the pinned directory; missing config is empty. Refuse symlinks, non-regular files, multiply linked write targets and malformed TOML. Validate all recognised keys through `selection.rs`.                                                                                   |
| Edit       | Reread under lock, check expected role and edit only `versions.<role>` using `toml_edit::DocumentMut`, including inline and dotted tables. Preserve other fields and decoration. Clear removes the key, never the file. Identical values and absent clears skip publication.                 |
| Publish    | Remove abandoned reserved temporary files under lock. Write a unique sibling `.config.toml.tmp-<nonce>` with exclusive create, mode `0600` or narrower. Reparse and check the exact value, sync, recheck original identity and bytes, then rename over `config.toml` and sync the directory. |
| Failure    | Before rename: unlink the temporary file and return failure. Rename is the commit point. A later sync error reports that the new value is visible but durability is uncertain; do not restore stale bytes.                                                                                   |

### Cache

```text
<cache_home>/winter/versions/<role>/<version>/
  <target>.lock                       persistent installer lock
  <target>/                           published entry; installer schema unchanged
    component.toml
    <relative executable>
  .staging-<target>-remove-<nonce>/   detached entry, never a selection candidate
```

```text
Shared entry check (engineering:checked-handoff), extending the installer's judge(entry):
  open below cache_home by directory descriptor; reject symlinks at each component, including lock files
  missing parent or target → Absent; any other open error → fault, never evidence of absence
  open component.toml without following links; absent or non-regular inside an existing entry → Invalid
  supply the opened file's bytes through ConfigFiles to read_table and to prepare under guard
  never reopen an unchecked path via HostFiles or reuse bytes from before the guard
  read_table → dispatch::validate(role, version, target) → normalized relative executable
  walk normalized components without following links; require a regular final file and execute access
  bad handoff → preserve NeedsNewerWinter or incompatible diagnostic; other faults → Invalid
  valid → Ready(entry / relative); OS loader errors remain replacement failures

HostVersionCache::install:
  both existing judge calls use this check; Invalid never goes to the source
  check the completed staging entry against the requested identity after writing the full manifest, before publication
  retain the installer's staged owner-execute requirement; never add a missing execute bit
  invalid staged entry → Unusable; staged sync or publish rename failure → Cache; discard own staging under lock
  successful rename → Fetched, retaining any parent sync warning; no rollback
  never fall back to weaker manifest-only success for a named, selected or already-present install
```

| Operation | Contract                                                                                                                                                                                                                                                   |
| --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Enumerate | Visit only `Role::ALL`, exact version names and this build's target. Ignore other targets, locks and staging. Missing root is empty; surface I/O failures.                                                                                                 |
| Inspect   | Use the installer's `entry_dir` and the shared entry check. Neither inspection nor holding an entry runs it or creates a file.                                                                                                                             |
| Hold      | Open the entry directory read-only, `O_DIRECTORY` with `O_NOFOLLOW` and `O_CLOEXEC`, take a shared advisory lock, and compare its device and inode with the published path after locking. Recheck manifest and executable under the guard.                 |
| Retire    | Acquire the installer's exclusive `<target>.lock` before the exclusive entry-directory lock. Recheck identity before detaching. Rename only that directory into its unique staging sibling and sync the parent. Never delete the version root or its lock. |
| Recover   | Sweep abandoned removal directories under the target lock on the next removal or the installer's existing staging sweep. A killed holder releases locks automatically. Never promote detached data.                                                        |

```text
LocalCommit lock order (omit unused locks, never upgrade a shared lock):
  uninstall        target.lock EX → entry EX if present → config.toml.lock EX
  first/use/update                  entry SH            → config.toml.lock EX
  clear                                                 → config.toml.lock EX
  prepared launch                   entry SH through exec
  exact installer  existing target.lock protocol; finish before entering LocalCommit
```

`Retirement::begin` can create missing lock parents, never a target entry. It can lock a corrupt directory without
requiring a usable manifest; protection is checked before `detach`. `detach` commits at rename; a later sync failure is
a committed removal with a warning. `finish` deletes relative to opened directories, unlinking internal links without
following them. The same rule applies to recovery. An abandoned removal tree is never reused as install staging.

The lock guarantee covers cooperating Winter processes sharing the same roots. An unrelated editor does not take these
locks; detect observed changes and fail stale rather than claiming atomicity across user edits and project files. No
schema migration, persistent latest pointer, global workspace registry or catalog cache.
