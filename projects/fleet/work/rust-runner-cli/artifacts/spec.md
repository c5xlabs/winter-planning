# Publish the outputs of a leased step

## Interfaces

`product:artifacts-parity`. Use `BLIZZARD_RUNNER_URL` as the base URL. It already contains the runner prefix. Substitute
`BLIZZARD_LEASE_ID` for `{lease_id}` and pass `BLIZZARD_LEASE_TOKEN` as `X-Blizzard-Lease-Token`. No operator session or
target flags. GET timeout: 30 s; POST timeout: 5 s.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner artifact create --name review/summary < summary.md
winter runner artifact staged --content
```

### `winter runner artifact commit`

Durably declare a git-commit artifact for REPO. Carries the `git_commit` kind only — an asset is declared through
`artifact create`. Node scope only. Echoes a confirmation naming REPO, BRANCH, and the sha on success.

```text
winter runner artifact commit [--env ENV] --repo REPO --branch BRANCH --commit COMMIT [--scope VALUE]
```

- `--env`: The leased environment the repo worktree lives in. Inferred while a chunk holds exactly one environment;
  required once it holds several.
- `--repo`: The repo's name in the environment's repo manifest (not an `owner/name` slug or URL). A name the manifest
  does not list is refused, naming the repos that are.
- `--branch`: The branch the commit was pushed to.
- `--commit`: The FULL commit sha (`git rev-parse HEAD`); an abbreviated sha fails verification against the pushed
  commit.
- `--scope`: Always `node` — `graph` and `system` are read-only and refused.

**HTTP:** `POST /api/leases/{lease_id}/git-commits`. Success: 200 · object with `environment_id`, `lease_id`, `note`,
`recorded`, `repo`.

**Result:** Send `repo`, `branch`, `commit` and, if given, `environment_id`. Print the recorded repository, branch and
SHA followed by the optional server note.

### `winter runner artifact create`

Durably submit an asset artifact for a `produces:` NAME (content on stdin), node scope only. A submission *stages* the
content, published into the envelope only on completion — read it back with `artifact staged`. Empty stdin is refused
locally. Content the hub's check refuses — it fails the format the chunk's graph's delivery applies to NAME — is refused
with the delivery-time message and nothing stored. When the hub gives no usable verdict the content is stored unchecked.
A recorded submission is a durable local save, never acceptance: delivery still judges it. Any refusal exits non-zero
rather than silently losing the submission.

```text
winter runner artifact create --name NAME [--scope VALUE]
```

- `--name`: The `produces:` name this content is submitted for.
- `--scope`: Always `node` — `graph` and `system` are read-only and refused.

**HTTP:** `POST /api/leases/{lease_id}/attachments`. Success: 200 · object with `bytes`, `lease_id`, `name`, `recorded`.

**Result:** Send `{"name":"NAME","content":"…"}` from stdin. Report the returned name and byte count, never the
contents. Empty input or a format rejection must leave earlier staged data intact.

### `winter runner artifact get`

Read one published artifact by NAME, passed literally, slashes included, from node, graph, or system scope. Refused when
NAME is unknown or resolves in more than one scope (naming them). Preserve the refusal without a staged lookup or hint.
`--content` prints raw asset text, refused for a git-commit artifact, which carries none.

```text
winter runner artifact get [NAME] [--name NAME] [--node NODE] [--epoch N] [--scope VALUE] [--content]
```

- `--name`: The artifact's NAME, as an alternative to passing it positionally.
- `--node`: The producing node's name, to read that one node's series of a NAME several nodes emit (a bare read returns
  the newest). Neither a graph declaration nor a system artifact has a producing node, so this narrows to node scope on
  its own — pairing it with `--scope graph`/`--scope system` is a contradiction and is refused.
- `--epoch`: Read the entry of a node-scope series that `--all-epochs` lists under this number (a bare read returns the
  newest). This narrows to node scope, so pairing it with `--scope graph`/`--scope system` is refused. A number the
  series does not hold is refused, naming those it holds. Integer, `N>=0`.
- `--scope`: Resolve NAME from one scope only — `node`, `graph`, or `system`. Omitted searches all three, and a NAME
  present in more than one scope is ambiguous — unless `--node` or `--epoch` narrows to node scope. Choose one of
  `node`, `graph`, `system`.
- `--content`: Print the raw asset text to stdout instead of JSON (errors on a git-commit artifact).

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/leases/{lease_id}/artifacts/{name}`. Success: 200 · object with `branch_name`, `commit_hash`,
`content`, `epoch`, `kind`, `name`, `node_name`, `repo`, `scope`.

**Result:** Default output is the published JSON record. `--content` writes exact asset text without a trailing newline
added by the CLI. Reject content requests for commits. If both name forms are given they must agree.

### `winter runner artifact list`

List artifacts as kind-discriminated JSON — the newest entry of each node-scope series, the graph mint's declarations,
and blizzard's system artifacts. `--scope` narrows to one scope, `--all-epochs` adds earlier entries, and `--content`
includes the otherwise elided content. Also includes this node-step's own staged submissions, marked `"staged": true`;
published entries carry `"staged": false`.

```text
winter runner artifact list [--content] [--scope VALUE] [--all-epochs]
```

- `--content`: Include each artifact's full content instead of just its byte length.
- `--scope`: Filter to one scope — `node` (this node-step's own artifacts), `graph` (the graph mint's baked-in
  declarations), or `system` (system documents). Omitted reads all three. Choose one of `node`, `graph`, `system`.
- `--all-epochs`: Include the earlier entries of each node-scope series, newest first, each naming its node and `epoch`.
  Graph and system scope keep no earlier entries, so pairing this with `--scope graph`/`--scope system` is refused.

**HTTP:** `GET /api/leases/{lease_id}/artifacts` → `GET /api/leases/{lease_id}/attachments` (second read only for node
or unfiltered scope).

**Result:** Merge published entries first, then node-scope staged entries, marking each with `staged`. If only the
staged read fails, warn on stderr and return published results.

### `winter runner artifact staged`

List this node-step's own staged (not-yet-published) submissions, node scope only. A fresh `artifact create` shows up
here immediately; `--content` gives the full text.

```text
winter runner artifact staged [--content] [--scope VALUE]
```

- `--content`: Include each staged submission's full content instead of just its byte length.
- `--scope`: Always `node` — `graph` and `system` hold no staged submission and are refused.

**HTTP:** `GET /api/leases/{lease_id}/attachments`. Success: 200 · array of records with `content`, `name`.

**Result:** Without `--content`, emit an array of names and UTF-8 byte counts. With it, return the staged records
including content.

### `winter runner attach`

Deprecated alias for `winter runner artifact create`. Kept working, hidden from `--help`: it warns on stderr and
delegates with identical behavior.

```text
winter runner attach --name NAME
```

- `--name`: The `produces:` name this content is submitted for.

**HTTP:** `POST /api/leases/{lease_id}/attachments`. Success: 200 · object with `bytes`, `lease_id`, `name`, `recorded`.

## Flows

For `get`, require a nonempty name (missing or conflicting names exit 1). Percent-encode the name preserving `/`. Send
supplied `node`, `scope` and `epoch` including zero. `list` sends optional `scope` and `all_epochs=true` only when
requested. Let the service judge incompatible read filters. `--content` always acts on the client.

After validating a successful `get` without `--content` or `staged --content`, print the original response text followed
by a newline. `list` skips the staged request entirely for graph and system scopes.

For `list` preserve every field except that without `--content` each row replaces `content` with `bytes` (UTF-8 length,
null for absent or null content). Never deduplicate a staged name against a published name. A malformed staged success
fails the list; only a failed request degrades it. For `get --content` an unknown kind without content fails; an unknown
kind with content remains readable. `create`, `commit` and `staged` accept all three scope names but refuse graph and
system locally with exit 1. Do not send scope on these routes.

For `get`, dispatch on problem `type`, consulting legacy `detail.code` only when `type` is absent
(`decision:fleet-cli-parity/refusal-identity`). Neither identifies a published miss on this Runner route. A missing
artifact and an unavailable epoch both return 404 with text detail. The Hub's
`urn:blizzard:problem:system-artifact-not-found` belongs to its system lookup. On refusal, exit 1 with the original
error. Never probe `GET /api/leases/{lease_id}/attachments` or suggest staged readback, even for node or omitted scope
without an epoch.
