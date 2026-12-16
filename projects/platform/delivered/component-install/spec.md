# Winter component install spec

## System

```mermaid
flowchart LR
    cli["winter install"] --> platform["winter-platform: run_install"]
    platform -->|"no-argument form: dispatch::resolve, read only"| sel[".winter/config.toml pin, ancestor .winterrc, user config.toml"]
    platform -->|"VersionCache port"| cacheadapter["HostVersionCache: lock, stage, extract, rename"]
    cacheadapter -->|"ReleaseSource port"| source["GitHubReleases"]
    source -->|"HTTPS, via HTTPS_PROXY when set"| gh["github.com release assets, api.github.com"]
    cacheadapter --> cache["XDG_CACHE_HOME/winter/versions/"]
    dispatch["winter role: dispatch"] -->|"read"| cache
```

| Role        | Executable         | Release repository         |
| ----------- | ------------------ | -------------------------- |
| `workspace` | `winter-workspace` | `c5xlabs/winter-workspace` |
| `hub`       | `winter-hub`       | `c5xlabs/winter-fleet`     |
| `runner`    | `winter-runner`    | `c5xlabs/winter-fleet`     |

The table is compiled into `winter` (`decision:component-install/release-source`). Only a
[component rehearsal](#component-rehearsal) can substitute a repository for one request. Hub and runner share one
`v{version}` tag under `decision:release-versioning`. Fleet's services are never installation targets.

| External dependency       | Use                                                      | Limits the design relies on                                           |
| ------------------------- | -------------------------------------------------------- | --------------------------------------------------------------------- |
| GitHub release asset URLs | Archive and `.sha256` download                           | `302` to a CDN host over HTTPS; connect 10 s, stall 30 s              |
| GitHub REST API           | Tell an unknown version from a missing target            | 60 requests/hour per IP unauthenticated; called only after a `404`    |
| Host certificate store    | Server trust (`decision:component-install/https-client`) | Loaded once, at the first request, by `rustls-native-certs`           |
| Host filesystem           | Cache entries, staging, locks                            | `rename(2)` atomic within one filesystem; `flock(2)` advisory         |
| Host C compiler           | `ring`'s C and assembly in every build                   | The Linux host's `gcc` builds the musl target of its own architecture |

Under `decision:component-install/cache-write-boundary`, installation reaches the network and the cache through two new
ports, each with a host adapter beside it and a `Host` field in `main.rs`, as `changes.md` requires of a new effect.

| Module or file                                               | Change                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `crates/platform/src/install.rs`                             | New: `Release`, `InstallRequest`, `InstallScope`, `Limits`, the `ReleaseSource` and `VersionCache` ports, their errors, `run_install`, `InstallReport`                                                                                                                                                                       |
| `crates/platform/src/install/cache.rs`                       | New: `HostVersionCache`, the host adapter for `VersionCache`; entry check, lock, staging sweep, extraction, manifest write, publish rename                                                                                                                                                                                   |
| `crates/platform/src/install/github.rs`                      | New: `GitHubReleases`, the host adapter for `ReleaseSource`; HTTP, TLS, redirects, proxy, lookup                                                                                                                                                                                                                             |
| `crates/platform/src/cli.rs`                                 | `install` registered as a clap subcommand; `Request::Install`; `Control::InstallHelp`; `select_route` maps `install` before the generic subcommand arm; `install_reply`; the `NotCached` hint line; `help_content_is_production_only` stops banning `install`                                                                |
| `crates/platform/src/capture.rs`                             | `install_capture_failure_reply`, prefix `winter: cannot install:`, exit `126`                                                                                                                                                                                                                                                |
| `crates/platform/src/dispatch.rs`                            | `validate` and `Fault` become `pub(crate)`; a `pub(crate) entry_dir(cache_home, role, version, target)` that `prepare` and `cache.rs` share; no behaviour change                                                                                                                                                             |
| `crates/platform/src/lib.rs`                                 | Re-exports the new public items                                                                                                                                                                                                                                                                                              |
| `crates/cli/src/main.rs`                                     | `Host.releases` (a factory from the snapshot and optional fork to a `ReleaseSource`) and `Host.cache` (a `VersionCache`); the `install` route function; `modern` passes its snapshot to the dispatch failure renderer                                                                                                        |
| `crates/platform/Cargo.toml`, `about.toml`                   | The crates below; `accepted` gains the license families they bring                                                                                                                                                                                                                                                           |
| `.cargo/config.toml`                                         | `[env]` `CC_x86_64_unknown_linux_musl = "gcc"` and `CC_aarch64_unknown_linux_musl = "gcc"`, not forced, so `ring` builds for musl in the release jobs and the release-smoke test's production build without a musl cross compiler                                                                                            |
| `context/tooling/development.md`, `scripts/bootstrap-dev.sh` | `gcc` added to the Linux host prerequisites and to bootstrap's prerequisite check, for `ring`'s musl build; an `install` row in the checkout CLI's route table: reads selections and the XDG directories, writes the caller's version cache, and reaches the release source                                                  |
| `crates/test-harness`, its `Cargo.toml`                      | Loopback fixture release source over HTTP and over HTTPS with `rustls` and a checked-in, long-lived fixture CA and server certificate; `CONNECT` proxy over `std::net`; fixture archive builder with `tar`, `lzma-rust2`'s encoder, and `sha2`                                                                               |
| `context/architecture/structure.md`                          | Package responsibility; the `install` modules; a Version cache install owner beside `prepare`; the two seams and the `std::env` reads below; install deriving XDG directories too; an Install write boundary and "no route writes a cached release" narrowed to dispatch; the `InstallError` and install `CaptureError` rows |
| `context/architecture/changes.md`                            | The cache write named as decided, and an `install` row: the release table and asset names live in `install/github.rs`, the cache protocol in `install/cache.rs`, what an archive must declare in `install/cache.rs` and the harness archive builder, and each bound in `Limits`                                              |
| `context/standards/testing.md`                               | The install test subjects, with their tier, location, and filter                                                                                                                                                                                                                                                             |
| `context/verification/exercises.md`, `matrix.md`             | An install exercise under `winter:manual`, whose scope line names it; the gate exercise injects a missing `gcc` into bootstrap                                                                                                                                                                                               |

```toml
# crates/platform/Cargo.toml additions; decision:component-install/https-client
ureq = { version = "3.5", default-features = false, features = ["rustls-no-provider"] }  # 3.5: per-read timeout; no webpki-roots
rustls = { version = "0.23", default-features = false, features = ["ring", "std", "tls12"] }
rustls-native-certs = "0.8"
sha2 = "0.11"                                         # the version lzma-rust2's xz check already uses
tar = { version = "0.4", default-features = false }  # no xattr: nothing from the archive sets quarantine or other attributes
lzma-rust2 = { version = "0.26", default-features = false, features = ["std", "xz"] }  # streaming pure Rust xz decoder
```

`GitHubReleases` gives `ureq` the `ring` provider through `TlsConfig::unversioned_rustls_crypto_provider` (its one call
of `rustls::crypto::ring::default_provider`, deprecated since `rustls` 0.23.48, carries `#[allow(deprecated)]` and a
comment naming the decision, as `-Dwarnings` requires) and the host's roots as `RootCerts::Specific`, so no bundled root
store is compiled in. `about.toml`'s `accepted` gains exactly the families `cargo dev notices` then reports:
`Apache-2.0` and `ISC` (`ring`, `untrusted`, `rustls-webpki`, `lzma-rust2`) and `BSD-3-Clause` (`subtle`), under
`decision:release-automation/distribution-license`; it also enables cargo-about's `ring` workaround, which supplies
`ring`'s license texts.

## Domain

```rust
// Role, Version, Selection, DispatchEnv, DispatchError, ConfigFiles, HostFiles: the launcher shim's spec and dispatch.rs.

pub struct Release {
    pub role: Role,
    pub version: Version,     // exact; Version::parse ran before any path join or URL
    pub target: &'static str, // winter's own compile-time target triple
}

pub struct InstallRequest {
    pub release: Option<(Role, Version)>, // from cli.rs; None = the no-argument form
}

// install.rs; engineering:workspace-rehearsal. Role::name() is the canonical CLI spelling.
pub(crate) fn repo_variable(role: Role) -> String {
    format!("WINTER_{}_RELEASE_REPO", role.name().to_ascii_uppercase())
}
pub struct ReleaseFork { role: Role, repository: String }
impl ReleaseFork {
    pub fn for_request(request: &InstallRequest, inherited: &[(OsString, OsString)])
        -> Result<Option<Self>, InvalidReleaseRepo>;
    pub fn role(&self) -> Role;
    pub fn repository(&self) -> &str;
    pub fn cache_home(&self, base: &Path) -> PathBuf;
}
pub struct InvalidReleaseRepo { role: Role } // never stores the raw value

pub enum InstallScope {
    Release(Role, Version),
    Selected(DispatchEnv), // the no-argument form; the only one main captures a working directory for
}

pub enum InstallOutcome {
    Fetched { sync_warning: Option<std::io::Error> }, // parent sync after the publishing rename
    AlreadyPresent,
}

pub struct Limits {
    pub archive: u64,        // engineering:archive-confinement: downloaded bytes
    pub extracted: u64,      // engineering:archive-confinement: decoded tar bytes
    pub decoder_memory: u64, // engineering:archive-confinement: xz dictionary and decoder state
    pub connect: Duration,   // engineering:download-bounds
    pub stall: Duration,     // per read
    pub lock_wait: Duration,
    pub lock_poll: Duration,
}
impl Limits {
    pub const DEFAULT: Limits = Limits {
        archive: 512 << 20, extracted: 1 << 30, decoder_memory: 256 << 20,
        connect: Duration::from_secs(10), stall: Duration::from_secs(30),
        lock_wait: Duration::from_secs(300), lock_poll: Duration::from_millis(100),
    };
}

pub trait ReleaseSource {
    /// The published SHA-256 of the release's archive.
    fn checksum(&self, release: &Release) -> Result<[u8; 32], SourceError>;
    /// Streams at most `Limits.archive` bytes. Returns the requested archive URL, never a signed redirect URL.
    fn download(&self, release: &Release, into: &mut dyn std::io::Write) -> Result<String, SourceError>;
}

pub trait VersionCache {
    /// Makes `release` a valid entry under `cache_home`, fetching it from `source` only when absent.
    fn install(&self, release: &Release, cache_home: &Path, source: &dyn ReleaseSource)
        -> Result<InstallOutcome, InstallError>;
}

pub enum Bound { Connect, Stall, Size } // engineering:download-bounds, engineering:archive-confinement

pub enum SourceError {
    UnknownVersion { repository: String },        // effective repository, including a fork
    NotPublishedForTarget { repository: String }, // release exists, no archive for release.target
    Network { url: String, detail: String, bound: Option<Bound> }, // refused redirects, TLS, proxy, rate limit;
                                                                   // url is the variable name for a bad base or proxy
    MalformedChecksum { url: String },
}

pub enum InstallError {
    Source { release: Release, cause: SourceError },
    ChecksumMismatch { release: Release, url: String },
    Unusable { release: Release, reason: String },     // engineering:archive-confinement, engineering:installed-manifest
    NeedsNewerWinter { release: Release, entry: Option<PathBuf>, declared: u32, supported: u32 }, // above HANDOFF; entry = the cached one
    InvalidEntry { release: Release, dir: PathBuf, reason: String },      // an existing entry dispatch would refuse
    LockTimeout { release: Release, lock: PathBuf },
    Cache { release: Release, path: PathBuf, cause: std::io::Error },     // local filesystem failure
}

pub struct RoleResult {
    pub role: Role,
    pub version: Option<Version>, // None when the role's selection file was invalid
    pub result: Result<InstallOutcome, InstallFailure>,
}

pub enum InstallFailure {
    Install(InstallError),
    Config(DispatchError), // DispatchError::InvalidConfig from resolve, no-argument form only
}

pub struct InstallReport {
    pub results: Vec<RoleResult>,         // in role order; empty when nothing was selected
    pub unselected: Option<Vec<PathBuf>>, // Some when the no-argument form found no selection and no failure
}

pub fn run_install(scope: InstallScope, target: &'static str, cache_home: &Path,
                   files: &dyn ConfigFiles, cache: &dyn VersionCache, source: &dyn ReleaseSource) -> InstallReport;
pub fn install_reply(report: InstallReport) -> Reply; // cli.rs renders it; the platform writes no stream
pub fn rehearsal_reply(fork: &ReleaseFork, home: &Path, report: InstallReport) -> Reply;
pub fn invalid_release_repo_reply(error: InvalidReleaseRepo, version: &Version) -> Reply;
pub fn dispatch_failure_reply(error: DispatchError, inherited: &[(OsString, OsString)]) -> Reply;

pub struct HostVersionCache<'a> { files: &'a dyn ConfigFiles, limits: Limits }   // install/cache.rs
impl<'a> HostVersionCache<'a> { pub fn new(files: &'a dyn ConfigFiles, limits: Limits) -> Self; }

impl GitHubReleases {                                                            // install/github.rs
    pub fn from_environment(inherited: &[(OsString, OsString)], winter_version: &'static str, limits: Limits) -> Self;
    pub fn with_release_fork(self, fork: &ReleaseFork) -> Self; // stores the role and validated slug together
}
```

`HostVersionCache` reads every `component.toml`, cached or staged, through the `ConfigFiles` it is given, with
`selection::read_table`, and judges it with `dispatch::validate`, so an entry is present exactly when dispatch would run
it. Tests build it, and `GitHubReleases`, with small `Limits` to reach each bound in milliseconds; `main.rs` passes
`Limits::DEFAULT`.

`GitHubReleases::from_environment` derives its inputs from the captured snapshot, as `xdg_homes` does; building it makes
no request and cannot fail. `winter_version` is `CliIdentity.version` and fills `User-Agent`.

| Input                             | Read from           | Default                  | Use                                                                                                                 |
| --------------------------------- | ------------------- | ------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| `WINTER_<ROLE>_RELEASE_REPO`      | Snapshot            | unset                    | Only `ReleaseFork::for_request` reads the value; the `NotCached` hint checks key presence                           |
| `WINTER_RELEASE_DOWNLOAD_URL`     | Snapshot            | `https://github.com`     | Base for archives and checksums; verification fixtures                                                              |
| `WINTER_RELEASE_API_URL`          | Snapshot            | `https://api.github.com` | Base for the release lookup; verification fixtures                                                                  |
| `GITHUB_TOKEN`                    | Snapshot            | unset                    | Bearer token on lookups to the default API base only                                                                |
| `HTTPS_PROXY`, then `https_proxy` | Snapshot            | unset                    | `http://` or `https://` proxy, tunnelled with `CONNECT`; TLS stays end to end                                       |
| `NO_PROXY`, then `no_proxy`       | Snapshot            | unset                    | Comma list, entries trimmed, empty ones ignored; `ureq` matches `*`, an exact host, or a `.suffix`/`*suffix` domain |
| `SSL_CERT_FILE`, `SSL_CERT_DIR`   | Process environment | unset                    | Read by `rustls-native-certs` when it loads the host's roots                                                        |

The agent's proxy is always set explicitly: built with `ProxyBuilder` from the snapshot's proxy and `NO_PROXY` entries,
or `None` when the snapshot names no proxy. `ureq`'s `Config::default()` still reads `ALL_PROXY`, `HTTPS_PROXY`,
`HTTP_PROXY`, and `NO_PROXY` from the process environment, and that result is always replaced, so it has no effect.
`rustls-native-certs` offers no way to pass it an environment, so the certificate variables are honoured from the
process. These two are the reads of `std::env` outside `main.rs`; `structure.md` records them beside the host effects
that are not injected. The adapter builds its `ureq` agent at its first request and loads the roots only when a request
first needs TLS, an `https://` URL or proxy, so a run that finds its entries present, or whose every URL is loopback
`http://`, never loads them. A store that yields no root fails every request as `Network`.

A base that is neither an absolute `https://` URL nor `http://` with host `127.0.0.1`, `::1`, or `localhost`, or a
non-empty proxy that is not an absolute `http://` or `https://` URL, makes every `checksum` and `download` call fail
before connecting, as `Network` naming the variable (`engineering:https-transport`); an install that finds its entry
present never calls the source, so it still succeeds.

## Interfaces

```text
winter install <role> <version>      # product:install-component-version
winter install                       # product:install-selected-versions
winter install --help                # Control::InstallHelp: the install subcommand's own help
```

`install` is a registered clap subcommand recognized only at the leading platform position, like the other platform
controls (`decision:launcher-shim/routing-boundary`); it is not in `LEGACY_COMMANDS` and takes no name from the legacy
CLI. It appears in the root help's `Commands:` section, from clap, and not in `SURFACE`. `select_route` handles the
`install` token before the generic registered-subcommand arm: matches become `Request::Install`, clap's `DisplayHelp`
becomes `Control::InstallHelp`, and any other clap error is a `UsageError`. `control_reply(Control::InstallHelp)`
renders the subcommand's help, trimmed as the root help is. A first-argument `--winter=PATH` with `install` is the
existing usage error. Root `-v` is accepted and adds nothing: install output is already the outcome of each release.

| Invocation                                                   | stdout                             | stderr                                                                    | Exit  |
| ------------------------------------------------------------ | ---------------------------------- | ------------------------------------------------------------------------- | ----- |
| Named release fetched or already cached                      | One outcome line                   | Sync warning if any                                                       | `0`   |
| Named release fails                                          | One outcome line                   | One diagnostic                                                            | `1`   |
| No argument, every selection satisfied                       | One outcome line per selected role | Any sync warnings                                                         | `0`   |
| No argument, any role fails                                  | One outcome line per selected role | One diagnostic per failed role and any sync warnings                      | `1`   |
| No argument, no role has a selection                         | Empty                              | `winter: cannot install: no version is selected; searched:` and the files | `1`   |
| Cache or config directory cannot be derived; cwd unreadable  | Empty                              | `winter: cannot install: <CaptureError>`                                  | `126` |
| Unknown role, malformed version, role without version, extra | Empty                              | clap usage error                                                          | `2`   |

The named form's stderr above is for official installs; [component rehearsal](#component-rehearsal) adds a source line.
Both forms derive the XDG directories through `xdg_homes`, as dispatch does, so an underivable config home fails the
named form too. The no-selection diagnostic lists each searched file once, in the order the roles first searched it.

```text
outcome lines (stdout), role order workspace, hub, runner; parseable as "<role> <version|-> <outcome>":
  workspace 1.4.0 fetched
  hub 2.0.0 already-present
  runner 1.9.2 failed
  workspace - failed            # its selection file is invalid, so no version was read

diagnostics (stderr), one per failed role, "winter: cannot install <role> <version>: <cause>":
  ... : no release v1.9.2 in c5xlabs/winter-fleet
  ... : release v1.9.2 in c5xlabs/winter-fleet has no archive for aarch64-apple-darwin
  ... : network failure for <url>: no bytes for 30 s
  ... : network failure for <url>: connection not made within 10 s
  ... : network failure for <url>: redirect to non-HTTPS <location> refused
  ... : network failure for <variable>: not an allowed URL      # the value is never echoed; it may hold credentials
  ... : malformed checksum at <url>
  ... : checksum mismatch for <url>
  ... : release needs a newer winter: it declares handoff 2; this winter supports 1
  ... : cache entry <dir> needs a newer winter: it declares handoff 2; this winter supports 1
  ... : not a usable component: archive exceeds 536870912 bytes   # Bound::Size from the source
  ... : not a usable component: <reason>        # e.g. "entry winter-runner-x86_64-unknown-linux-musl/../x is outside the archive directory"
  ... : cache entry <dir> is invalid (<reason>); remove it to fetch it again   # includes a missing component.toml
  ... : another install of this release held <lock> for 300 s
  ... : cannot write <path>: <io error>
  winter: cannot install workspace: invalid configuration <file>: <reason>   # InvalidConfig, the dispatch wording

Fetched with sync_warning (stderr; stdout still says fetched):
  winter: warning: installed <role> <version> but could not sync the cache directory: <io error>

dispatch NotCached, extended (launcher shim; still exit 127):
  winter: cannot run runner: version 1.9.2 (from /srv/.winterrc) is not cached; expected <dir>
  winter: run `winter install runner 1.9.2` to fetch it

replacement second line when WINTER_RUNNER_RELEASE_REPO is set:
  winter: run `env -u WINTER_RUNNER_RELEASE_REPO winter install runner 1.9.2` to fetch it
```

`main.rs::modern` passes `&env.inherited` to `dispatch_failure_reply(error, inherited)` from the existing dispatch
snapshot. Only for `NotCached`, check for the key `repo_variable(selection.role)` without reading or validating its
value. Even an empty value requires the `env -u <key>` prefix. This removes only that key for the suggested command,
preserving the caller's cache home. Other keys do not change the hint.

The numbers in the bound diagnostics are the `Limits` in force. When the `NotCached` directory exists without a
manifest, the install the hint names reports that entry invalid, naming what to remove.

### Component rehearsal

| Parsed role | `repo_variable(role)`           |
| ----------- | ------------------------------- |
| `workspace` | `WINTER_WORKSPACE_RELEASE_REPO` |
| `hub`       | `WINTER_HUB_RELEASE_REPO`       |
| `runner`    | `WINTER_RUNNER_RELEASE_REPO`    |

```text
# product:workspace-rehearsal; decision:component-install/workspace-rehearsal
ReleaseFork::for_request(request, snapshot)
  anything except explicit install <role> <exact-version> → None without inspecting overrides
  key = repo_variable(role)          # derive after CLI parsing; environment keys cannot register roles
  key absent → None                  # no global or Fleet fallback; ignore all other roles' values
  present → validate the entire value as ASCII owner/repo, no trimming or URL decoding
    owner  1..39 bytes, ASCII letters, digits or single interior hyphens
    repo   1..100 bytes from [A-Za-z0-9._-], excluding "." and ".."
    exactly one slash; reject empty, non-UTF-8, URLs, credentials, path prefixes, queries and fragments
    invalid → InvalidReleaseRepo { role } before cache lookup or network, even for an existing release
    valid   → Some(ReleaseFork { role, repository: lowercase(owner/repo) })  # GitHub names are case-insensitive

base = xdg_homes(snapshot).cache_home
home = base/winter/rehearsals/<owner>/<repo>              # also when the supplied slug is the official one
```

Neither selection files nor the archive can supply this input. The value names a public repository; no fork ancestry
lookup is needed. The exact request must come from the command line, never from resolving a selection or discovering a
version. Selection, cache lookup, launch and catalog lookup ignore these variables. When hub and runner use the same
fork they share a cache home, but keep separate role directories and request different assets under the same tag.

```text
# cli.rs; preserve install_reply's stdout and exit status for a valid override
rehearsal_reply         prepend to stderr on success or failure:
  winter: <role> rehearsal from <owner>/<repo>; XDG_CACHE_HOME=<home>
invalid_release_repo_reply                               # exit 1, do not echo the supplied value
  stdout: <role> <version> failed
  stderr: winter: cannot install <role> <version>: <key> must be owner/repo
```

```sh
# Disposable directory with .winterrc selecting workspace = "0.1.0-rc.1" in [versions].
# Set XDG_CACHE_HOME to an absolute temporary directory for the exercise.
# In winter:manual both release bases point at the loopback fixture, never live GitHub.
WINTER_WORKSPACE_RELEASE_REPO=example/workspace-fork winter install workspace 0.1.0-rc.1
XDG_CACHE_HOME="$XDG_CACHE_HOME/winter/rehearsals/example/workspace-fork" winter workspace --version

# Independent overrides, even for two binaries from the same release.
WINTER_HUB_RELEASE_REPO=example/fleet-fork winter install hub 0.1.0-rc.1
WINTER_RUNNER_RELEASE_REPO=example/fleet-fork winter install runner 0.1.0-rc.1
```

### Release source

```text
# engineering:workspace-rehearsal; choose once for checksum, archive, tag lookup and diagnostics
repo = fork.repository() if client has a fork and role == fork.role(), else role table repository
# never retry against a different repository; executable and asset names always come from the role table
archive  = {executable}-{target}.tar.xz
checksum: GET {download}/{repo}/releases/download/v{version}/{archive}.sha256
          200 -> first 64 characters must be hex (either case), else MalformedChecksum; a body over 4 KiB -> MalformedChecksum
archive:  GET {download}/{repo}/releases/download/v{version}/{archive}
          200 -> stream to `into`, counting bytes; > Limits.archive -> Network { bound: Size }
on 404 from either:
          GET {api}/repos/{repo}/releases/tags/v{version}
          Accept: application/vnd.github+json
          Authorization: Bearer $GITHUB_TOKEN     # only when set and {api} is the default base
          -> 401 with a token: once more without it
          -> 404 -> UnknownVersion                # also a repository that does not exist
          -> 200 -> NotPublishedForTarget
          -> 403 or 429 with x-ratelimit-remaining: 0
                 -> Network "GitHub API rate limit reached; set GITHUB_TOKEN to raise it"
          -> other -> Network with the status
other status from either GET -> Network with the status

redirects: ureq follows none (max_redirects 0); the adapter follows up to 5 itself
  3xx with Location -> resolve against the current request URL before following
    https -> allowed
    http  -> allowed only if base, current request and destination are all loopback http (same hosts as for bases)
    otherwise -> Network "redirect to non-HTTPS ... refused" before connecting or streaming the body
  the redirected request carries no Authorization header
a sixth 3xx -> Network "more than 5 redirects"
resolve and connect timeouts Limits.connect (Bound::Connect); per-read timeout Limits.stall (Bound::Stall); no overall deadline
User-Agent: winter/{winter_version}
```

A checksum fetch happens before the archive download, so an unknown version or missing target costs no archive bytes.

## Flows

```text
HostVersionCache::install(release, cache_home, source)       # engineering:verified-install
  root  = cache_home/winter/versions/<role>/<version>         # decision:version-cache
  entry = root/<target>
  judge(entry):                                               # same reads and validation as dispatch::prepare
    lstat entry absent                                   -> absent
    lstat fails otherwise                                -> Cache
    stat (following links) not a directory, or component.toml absent/unreadable -> InvalidEntry
    dispatch::validate ok                                -> present
    Fault::Handoff(n), n > HANDOFF                       -> NeedsNewerWinter { entry: Some(entry), declared: n }
    any other Fault                                      -> InvalidEntry
    # an entry judged anything but absent is never rewritten or removed
  judge(entry) present -> sweep_if_free; AlreadyPresent      # no network: engineering:cached-fetch-offline
  judge(entry) failed  -> that error
  sum = source.checksum(release)                              # before any write: an unknown version leaves nothing
  mkdir -p root
  open root/<target>.lock (create, never truncated or unlinked)
  flock(LOCK_EX | LOCK_NB), retried every Limits.lock_poll until Limits.lock_wait -> LockTimeout
  judge(entry) again: present -> sweep; unlock; AlreadyPresent; failed -> unlock; that error
  # a holder that failed published nothing, so this waiter fetches the release itself
  sweep: remove every root/.staging-<target>-*                       # only a lock holder creates one; any found is dead
  staging = root/.staging-<target>-<pid>; mkdir
  url = source.download(release, staging/archive.tar.xz), hashing as it writes
  hash != sum -> ChecksumMismatch { release, url }  # cache never reconstructs the repository from the role
  SourceError::Network { bound: Some(Size) } from either call -> Unusable   # an oversized archive is not a network fault
  stream staging/archive.tar.xz through XzReader::new_mem_limit(.., false, Limits.decoder_memory / 1024)
    into tar::Archive, counting decoded bytes; > Limits.extracted, or the reader's memory refusal -> Unusable
  extract -> staging/entry                                           # engineering:archive-confinement
    every path starts with "{executable}-{target}/"; that prefix is stripped, and the bare prefix is the entry itself
    only Regular and Directory entries; absolute, "..", Symlink, Link, Char, Block, Fifo, or other prefix -> Unusable
    files written with std::fs, mode & 0o755 (setuid, setgid, sticky, group/world write cleared); directories 0o755
    tar headers' owners, times, and extended attributes are not applied   # engineering:no-quarantine
  remove staging/archive.tar.xz
  declaration = read_table(staging/entry/component.toml)             # engineering:installed-manifest
    absent, not TOML, or either `handoff` or `executable` missing -> Unusable
  manifest = { role, version, target } of release + declaration's handoff and executable; other keys dropped
  dispatch::validate(manifest, role, version, target):
    Fault::Handoff(n), n > HANDOFF -> NeedsNewerWinter { entry: None, declared: n, supported: HANDOFF }
    any other Fault                -> Unusable with the fault's reason    # e.g. handoff 0, -1, or a string
    ok(relative) -> retain the normalized executable path for the final check
  write staging/entry/component.toml.tmp = manifest, fsync, rename over the declaration
  lstat staging/entry/relative after manifest replacement:
    missing, not a regular file, or (mode & 0o100) == 0 -> Unusable; never grant an absent execute bit
  fsync every file and directory in staging/entry
  rename(staging/entry, entry)                                       # success commits the fetch
  # On any error through this rename, remove own staging if created, unlock and return the InstallError.
  sync_warning = fsync(root).err()                                   # committed; never roll back or report failure
  remove staging (best effort; the next sweep clears leftovers); unlock -> Fetched { sync_warning }

sweep_if_free:                         # clears what a fetch killed after its publish rename left
  root/<target>.lock exists (never created here) and flock(LOCK_EX | LOCK_NB) succeeds at once
    -> sweep; unlock
  otherwise nothing; a failure here never fails the install
```

Tests inject filesystem errors inside the adapter at the staged sync, publishing rename and parent sync. The first two
return `InstallError::Cache`; only the last returns a committed `Fetched` with a warning.

A signal ends `winter` by its default action, with no handler: the kernel releases the `flock`, no entry exists unless
the publishing rename succeeded, and the next install of that release removes the dead staging directory under the lock,
whether it fetches or finds the entry present. Dispatch reads only `entry/component.toml`, so it sees either no entry or
a complete one. Staging never holds the archive once the entry is ready to publish. The lock file is part of the version
directory, not a temporary file, and stays once a fetch has taken it.

```text
run_install(InstallScope::Release(role, version), target, cache_home, files, cache, source)
  -> cache.install(Release { role, version, target }, cache_home, source)
  -> one RoleResult

run_install(InstallScope::Selected(env), target, cache_home, files, cache, source)   # env.cwd = /home/me/ws/alpha/repo
  -> for role in [workspace, hub, runner]:
       dispatch::resolve(role, &env, files)       # engineering:shared-selection; reads only
         NoSelection { searched } -> remember searched; no result
         InvalidConfig            -> RoleResult { version: None, Config(error) }, continue
         Selection                -> RoleResult from cache.install(...), continue
  -> no result at all -> unselected = Some(searched files of every role, each once, first-seen order)
```

`install_reply` writes one outcome line per `RoleResult`, emitting failures and sync warnings on stderr in role order,
or the no-selection diagnostic when `unselected` is `Some`. It exits `1` when any result failed or nothing was selected,
else `0`. A sync warning alone never changes the exit status.

```text
main.rs: Route::Foundation(Request::Install(request)) -> install(request, host, identity)
  snapshot = (host.environment)()
    homes    = xdg_homes(&snapshot)        # failure -> install_capture_failure_reply(error), 126
  fork     = ReleaseFork::for_request(&request, &snapshot)
               Err(error) -> return invalid_release_repo_reply(error, explicit version)
  home     = fork.cache_home(&homes.cache_home) when present, else homes.cache_home
  source   = (host.releases)(&snapshot, fork.as_ref())
               # GitHubReleases::from_environment(&snapshot, identity.version, Limits::DEFAULT)
               # apply with_release_fork only for Some(fork)
  scope    = request.release
               Some((role, version)) -> InstallScope::Release(role, version)
               None -> cwd = (host.cwd)()          # failure -> install_capture_failure_reply, 126
                       InstallScope::Selected(DispatchEnv { cwd, homes cloned, target: TARGET, inherited: snapshot })

  report   = run_install(scope, TARGET, &home, host.files, host.cache, &*source)
  reply    = rehearsal_reply(fork, &home, report) when present, else install_reply(report)
  # host.cache = HostVersionCache::new(&HostFiles, Limits::DEFAULT)
```

## Data

`HostVersionCache` uses the same layout under either cache home. A rehearsal changes the root passed to the existing
adapter, so the entry, staging directory and lock all move together. Dispatch uses the ordinary XDG rules.

```text
<base>/winter/versions/workspace/0.1.0-rc.1/<target>/                                          # official
<base>/winter/rehearsals/example/workspace-fork/winter/versions/workspace/0.1.0-rc.1/<target>/   # fork
```

```text
$XDG_CACHE_HOME/winter/versions/                      # decision:version-cache
  runner/
    1.9.2/
      x86_64-unknown-linux-musl/                      # entry: immutable once renamed into place
        component.toml                                # written by winter install
        winter-runner                                 # the executable, at the entry's root
        LICENSE
        THIRD-PARTY-NOTICES.md
        README.md
        CHANGELOG.md
      x86_64-unknown-linux-musl.lock                  # empty; persists
      .staging-x86_64-unknown-linux-musl-48213/       # active fetch, interrupted fetch or failed cleanup
        archive.tar.xz                                # removed once extracted
        entry/
```

```toml
# Archive: winter-runner-x86_64-unknown-linux-musl/component.toml — the static declaration every component release
# includes under decision:component-install/component-manifest; identical for every target and version.
handoff = 1
executable = "winter-runner"
```

```toml
# Entry: runner/1.9.2/x86_64-unknown-linux-musl/component.toml — written by winter install; dispatch validates it.
role = "runner"
version = "1.9.2"
target = "x86_64-unknown-linux-musl"
handoff = 1
executable = "winter-runner"
```

Unknown keys in the declaration are dropped from the written manifest. No garbage collection: an entry stays until the
person deletes it, and deleting one only means fetching it again.
