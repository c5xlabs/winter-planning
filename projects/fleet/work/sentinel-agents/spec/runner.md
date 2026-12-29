# On the runner

Serving, launching, and holding a sentinel's session. Paths are relative to Winter Fleet's `src/winter_fleet/`.

## Configuration

```toml
[[runner]]
name = "r-claude"
projects = [{ project = "winter", workspace = "main" }]
agents = 2
sentinels = [                                   # engineering:sentinel-binding. Absent or empty: serves none
  { serves = "tenant", counts = true },         # sentinels whose lifetime scope is tenant
  { serves = "project", project = "winter" },   # winter's conversations of project sentinels
  { serves = "all-projects" },                  # later projects included
]
```

`runner[].sentinels` is a `PASS` key in `HOST_REGISTRY`, seeded, edited, and reported like `projects`. `counts` defaults
to false. A project named by its own entry follows that entry over `all-projects`. Two entries for the same thing, or a
project the tenant does not have, are refused as a binding is. `agents` is required once any entry counts. No entry
needs a workspace, and a runner may have `projects = []`. `runner[].sentinel_env` is a list of variable names, described
under [The session](#the-session).

Both keys are checked and stored whether or not the epic's flag is on (`decision:sentinel-agents/behind-a-flag`). A host
key cannot be guarded by a flag the hub answers, since the answer arrives after the file is read. So while the hub's
answer is off the runner warns once that the keys are not in use, sends no `sentinels`, and never calls `take`.

```python
class RunnerRegistrationRequest:    # additions
    sentinels: list[SentinelBinding] | None = None   # None from a runner that predates this; it is offered none
```

## Taking up a sentinel

```text
runner/sentinels/: step Sentinels, after Fill and before Advance in runner/loop/tick.py
  hub_client() is None                    -> take nothing; the runner's status and log say why (below)
  gate = ThrottleGate(ctx).claims(Spawner(ctx).brakes())      # engineering:sentinel-throttle: the gate Fill asks
  braked or declining                     -> take nothing
  one conversation at a time per seat, as many seats as are waiting; take until `conversation` is null
  harnesses sent with take                = the available ones whose declaration has a sentinel launch (below); none: take nothing
  counted_free = free_slots(agents, chunks holding a lease + counted sentinel sessions) > 0
BindingFill uses the same count.
```

```mermaid
sequenceDiagram
    participant H as Hub
    participant R as Runner
    participant S as Session
    R->>H: take
    H-->>R: conversation, first wake
    R->>S: launch: instructions, notes, wake
    S-->>R: first reply
    R->>H: started
    H-->>R: limit_at
    loop while the turn runs
        S->>R: winter call
        R->>H: the CLI, under the conversation's token
        R->>H: turns, renewals
    end
    S-->>R: turn ended
    R->>H: invocation's usage, then closed
    H-->>R: next wake
    alt the gate admits, and the session is within its rotate bounds
        R->>S: resume with the wake
    else held back, rotated, or told to stop
        R->>H: end
    end
```

| Between events                                              | Then                                                                                         |
| ----------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `ThrottleGate` declines, or a brake is on                   | `end: held-back`. The offered wake goes back to the queue. `throttle.on_decline` is not read |
| `rotation_breach(rotate, …)` holds (`lifecycle/session.py`) | `end: rotated`; the next tick's `take` opens a new conversation, on this runner or another   |
| `stop` from the hub                                         | `end` with that cause                                                                        |

Each conversation has a driver, `SentinelDriver`, on a thread of its own, since the tick is 30 s. It owns the process,
the lease's renewals, the first reply, the turns, the time limit, the closes, and the resumes. `SentinelDriver.step()`
makes one pass and is what the thread repeats and a test calls. The tick's step only takes conversations and starts
drivers. This is an exception to `bzh:lane-contract`'s clause on hosting, which the change adds to that rule.

Compaction follows `compaction_window` inside the harness, as for a graph's session. A `usage_facts` row is written for
each invocation, so budget, pace, and the spend ceiling count it.

## The session

```text
working directory   <runner data>/sentinels/<conversation_id>/, created empty, mode 0700, removed when it ends
environment         the base allowlist of process/child_env.py, and from [worker], resolved as for a worker, only these and nothing else of passthrough, env, or env_file:
                    the declaration's new `sign_in_env` (Claude Code: CLAUDE_CONFIG_DIR, ANTHROPIC_API_KEY,
                    ANTHROPIC_AUTH_TOKEN, ANTHROPIC_BASE_URL, CLAUDE_CODE_OAUTH_TOKEN; OpenCode: XDG_DATA_HOME),
                    and the names in the runner's `sentinel_env = ["OPENROUTER_API_KEY"]`, for providers no list can hold;
                    WR_SENTINEL_SOCKET and WR_SENTINEL_SECRET for the tool server alone. No hub token
first message       three parts and nothing else: the instructions, the notes, the wake
later messages      the wake
model's first reply the first assistant event of the turn in the harness's own output stream that is not a provider
                    error, as the adapter already tells them apart. An error before it is a failed start, or the usage limit
turns               the harness's transcript source and normalizer, as for a chunk; sent to the hub as each one ends, at
                    least every 2 s while there are any, whatever transcripts.ship says (engineering:turns-streamed)
```

The hub never waits on turns and the session never waits on the hub for them. Turns not yet accepted are kept in the
runner's store and sent again, after the conversation ends and after a restart too, for a day.

### Held to two tools

The session gets web search, web fetch, and one tool, `winter`, from a server the runner starts
(`decision:sentinel-agents/tool-channel`). No harness is given a shell or a file tool, so there is no command pattern to
get around (`engineering:sentinel-tools`).

```jsonc
// runner/sentinels/tool_server.py: an MCP server over stdio, started by the harness as `winter-fleet runner sentinel-tool`
{
  "name": "winter",
  "description": "Run one winter hub command. …how to read what woke you, save notes, send a report, and find an earlier conversation",
  "inputSchema": {
    "type": "object",
    "required": ["args"],
    "additionalProperties": false,
    "properties": {
      "args": { "type": "array", "items": { "type": "string" } }, // ["chunk", "get", "ch_01J…"]
      "stdin": { "type": "string" }
    }
  }
}
```

```text
each call
  1. ask the runner, over the socket and with the secret, for the wake in hand: token, hub URL, tenant, traceparent.
     A call made before `started` is answered waits for it, within the call's own time limit. Refused if `started` fails,
     and after the wake closes.
  2. run the hub client the conversation started with (below), argv as given, never through a shell, in the conversation's
     directory, with a cleared environment and: WR_FLEET=1, WH_TOKEN (the wake's token), WH_URL, and WH_TENANT, as agent-access gives
     an agent-operator; WR_LEASE_TOKEN (the secret), WR_WORKER_URL, and WR_TRACEPARENT, as a worker has them; WH_SENTINEL=1; and WH_CALL_ID, a new call_<ulid>
  3. answer with its exit code, stdout, and stderr, 64 KiB in all, and the call id. Time limit: 120 s
```

The hub client is the native `winter hub`, which is installed apart from the runner's services. An older one would
ignore `WH_SENTINEL` and open any file it was told to, so the runner checks the client before it trusts it.

```python
# runner/sentinels/hub_client.py. Asked before `take`; a conversation keeps the answer it started with
def hub_client() -> Path | None:
    # `winter which hub`, offline, from the runner's data directory with the runner service's own PATH and HOME: the
    # client's own executable, run directly from then on, so no `.winterrc` can change it partway through.
    # None when there is no launcher or no installed client, or when its version is older than the runner's own release.
```

A declaration gains `sentinel_launch`, `None` by default. A harness without one is never sent with `take`, so it is
never handed a conversation, and a harness added later serves no sentinel until it is held to the tools.

| Harness     | Launch                                                                                                                                                                                                                                                                                                         |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Claude Code | `--tools "WebSearch,WebFetch" --strict-mcp-config --mcp-config <file> --setting-sources "" --disable-slash-commands --permission-mode dontAsk --allowedTools WebSearch WebFetch mcp__winter__winter`, on the first message and every resume. None of the runner's hooks, plugins, agents, or operator settings |
| OpenCode 1  | No launch. Neither the tool listing nor agent debug output includes the session's MCP tools before the first provider request.                                                                                                                                                                                 |
| OpenCode 2  | From 2.4.4, a private conversation directory with `opencode.json` naming the local `winter` server (`codemode: false`) and `websearch: {"provider": "random"}`. `DriveRequest.rules` denies `*`, then allows `webfetch`, `websearch`, and `winter_winter`. Reject every ask.                                   |

On OpenCode 2, install a runner plugin in `.opencode/plugins/` before creating or reopening the session. Before each
prompt, issue `POST /api/session/{id}/generate` with a fixed probe. In `session.http.request` for `kind: generate`,
answer locally through `event.response` and report `sessionID` and the names from the outgoing body's `tools` array.
Read `permissions` from `GET /api/session/{id}`. Require this session, exactly the three names and the ordered rules
above. A missing, empty, stale, mismatched or late report fails closed. Earlier versions cannot answer the probe. Check
`session.context` on every real turn, including WebSocket turns, and interrupt on an unexpected tool.

Use only trusted operator plugins. On 2.4.5 a later hook can replace even the probe response after the runner hook has
seen the request. The inventory describes what the runner hook saw, not what a later plugin might substitute.

The tool server is written on the official `mcp` Python package, 2.4 or later, the one `epic:mcp-server` uses. Whichever
epic lands first adds the dependency.

These replace what `harness.autonomy` would choose. Web fetch is denied for loopback and link-local hosts where the
harness has such a rule. A prompt goes to Claude Code on stdin, so notes never show in the process list, under any
harness. `IProcessLauncher.launch`, which gives every child an empty stdin today, takes the text to write; a worker's
launch still passes none.

```python
def confirm_lockdown(session) -> None:
    # Before `started` is sent: the tools the harness reports for the session are exactly the three, by name.
    # Claude Code: the `tools` of its init event. OpenCode: the session's resolved tools and rules, read back from it.
    # Anything else, or nothing reported: stop the process and end: start-failed, "this harness cannot be held to a
    # sentinel's tools", naming its version.
```

### The CLI inside it

```text
engineering:sentinel-cli. With WH_SENTINEL set, winter hub:
  refuses login, logout, whoami, key, connection, context, and --hub-url, --tenant, --as-key
  refuses every option or argument that names a local path, to read or to write. Each has the kind "file" in
    commands.json, which marks only some of them today, and a test fails an unmarked one. A command whose body comes
    from a file reads stdin: `-` is the only value accepted
  never opens a file, a browser, or an editor, the stored sessions and keys included
  sends X-Winter-Call: <WH_CALL_ID>, which the hub writes on every act of that request
```

## Stopping and restarting

| Event                                                  | What the runner does                                                                                                                                                         |
| ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The event's time limit passes                          | Kill the process group; send what turns there are and the invocation, summed from its transcript; `closed: time-limit`; `end`                                                |
| 100 s without an answered renewal, or `409 lease-lost` | Kill the process group, send the invocation and the turns there are, and remove the directory. Close nothing                                                                 |
| The runner is asked to stop                            | Take no more. A turn that ends within `shutdown_drain_seconds` is closed as finished; otherwise it is killed and `end: runner-stopped`                                       |
| The runner starts again                                | For each conversation its store holds open: kill a surviving process group (pid and start time, as `Resume` checks), `end: runner-stopped` with its version. None is resumed |

```sql
-- Runner store, scope "runner"
CREATE TABLE sentinel_conversations (
  conversation_id  TEXT PRIMARY KEY,
  runner_id        TEXT NOT NULL,
  sentinel_name    TEXT NOT NULL,
  project_slug     TEXT,
  lease_version    INTEGER NOT NULL,
  counts           BOOLEAN NOT NULL,
  harness_id       TEXT NOT NULL,
  session_id       TEXT,
  secret_hash      TEXT NOT NULL,          -- the tool server's
  pid INTEGER, pgid INTEGER, process_start_time TEXT,   -- written before the parent-death kill is disarmed, as a spawn's
  wake_id          TEXT,
  wake_summary     TEXT,
  wake_started_at  TIMESTAMP,
  queued_behind    INTEGER,
  context_tokens   INTEGER,
  turns            INTEGER NOT NULL,
  opened_at        TIMESTAMP NOT NULL,
  ended_at         TIMESTAMP,
  end_cause        TEXT
);
CREATE TABLE sentinel_turn_buffer (conversation_id TEXT, seq INTEGER, turn TEXT NOT NULL, PRIMARY KEY (conversation_id, seq));
-- usage_facts: lease_id, chunk_id, node_id, and epoch become nullable; conversation_id is added;
-- CHECK ((lease_id IS NULL) <> (conversation_id IS NULL))
-- A conversation's row has kind "sentinel", and generation counts its invocations from 1. The invariant that attributes
-- usage once reads (lease_id or conversation_id, generation, kind). Rows with no lease are in the runner's spending and
-- in none of its chunk or lease figures. The downgrade deletes them, then restores NOT NULL.
```

The hub token is held in memory only. `retention` removes ended conversations with the rest.
