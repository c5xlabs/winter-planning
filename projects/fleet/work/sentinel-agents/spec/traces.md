# Traces

Each wake that started is one trace (`product:sentinel-traces`). Paths are relative to Winter Fleet's
`src/winter_fleet/`.

```python
# foundation/trace_ids.py: engineering:wake-trace. Published prefixes, beside the chunk's.
def wake_trace_id(wake_id) -> str: ...                      # "winter-fleet-wake-trace/v1/" + wake_id
def wake_span_id(wake_id, role, discriminator="") -> str: ... # "winter-fleet-wake-span/v1/<wake_id>/<role>/<discriminator>"
```

| Span                | Told by | Parent       | Start → end                        | Role, discriminator               |
| ------------------- | ------- | ------------ | ---------------------------------- | --------------------------------- |
| `sentinel wake`     | Hub     | None         | `queued_at` → `closed_at`          | `wake`                            |
| `sentinel wait`     | Hub     | `wake`       | `queued_at` → `started_at`         | `wait`                            |
| `runner/invocation` | Runner  | `wake`       | One run of the model, as a chunk's | `invocation`, the invocation's id |
| The CLI's           | CLI     | `invocation` | One command, as a worker's         | The CLI's own                     |

| Attribute                                       | On               | Value                                                                                                |
| ----------------------------------------------- | ---------------- | ---------------------------------------------------------------------------------------------------- |
| `blizzard.sentinel.name`                        | Every span above | Its name                                                                                             |
| `blizzard.sentinel.scope`                       | Every span above | `tenant`, or the project's slug                                                                      |
| `blizzard.sentinel.wake.kind`                   | `sentinel wake`  | The wake kind                                                                                        |
| `blizzard.sentinel.wake.outcome`                | `sentinel wake`  | `finished`, `time-limit`, `runner-lost`, `usage-limit`, or `removed`; error status but for the first |
| `blizzard.conversation.id`                      | `sentinel wake`  | Joins the wakes of one conversation                                                                  |
| The token and cost attributes of a chunk's step | `sentinel wake`  | The sum of its invocations, and nowhere else in the trace                                            |

`sentinel wake` links to the root span of the step in the wake's `Cause`, when it has one, with the link reason
`caused-by`. No span carries instructions, notes, a report, a turn, or a command's arguments. These join
`contracts/traces/dictionary.json` as additions, under the prefix the dictionary uses when they land, which
`epic:winter-rebrand/trace-names` changes for every attribute at once, with goldens for a finished, a cut-short, and a
lost wake (`engineering:wake-trace-contract`).

```text
Hub export    TraceExportSweep reads a second corpus, wakes closed for longer than settle_seconds, with a cursor of its own
              (wake_trace_cursor), and tells `sentinel wake` and `sentinel wait`. A lost runner's wake is told like any other.
Runner        tells each invocation as it ends.
CLI           WR_TRACEPARENT is the running invocation's, asked for on every call and so never left over from an
              earlier wake (engineering:wake-trace-context). Its span goes to POST /v1/traces with the session's secret.
Receiver      a sentinel's secret resolves to its conversation. A span is kept when its trace is the wake in hand's, it is
              not one of the ids in the table's first three rows, and its parent is that wake's running invocation or
              another kept span. A span of a wake already closed is dropped.
Requests      blizzard.caller = "sentinel"; the hub continues a traceparent from a conversation's token only when its trace
              is the wake in hand's.
```
