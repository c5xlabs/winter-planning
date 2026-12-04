# Resolution order

The one written order, published as `docs/deployment/settings-resolution.md` and linked from `hub-settings.md`,
`runner-settings.md`, and each record's deployment page (`product:one-resolution-order`).

## Domain

| Where a value may be stated                     | Wins, first to last                                                                          |
| ----------------------------------------------- | -------------------------------------------------------------------------------------------- |
| A `boot` key                                    | CLI flag, then environment variable where the key names one, then the file, then the default |
| A `pass` or `session` key (an entry)            | The stored entry, then the default; the file only seeds a key with no entry                  |
| A node value                                    | The node's key, then its daemon's `node_defaults` key, then the code default                 |
| A record field (repository, forge, work source) | The record's field, then the code default                                                    |
| A captured landing term                         | The term captured on the visit's first turn, until the visit ends                            |
| A worker environment variable                   | `worker.env`, then `worker.env_file`, then a passthrough name, then the base allowlist       |

"The default" is the registry's declared default, which equals the constant the key replaced
(`engineering:today-defaults`).

## Interfaces

```python
# hub/config.py::TranscriptCapsConfig.transcript_caps — only an absent cap takes the default (today: `override or default`).
def transcript_caps(self) -> TranscriptCaps:
    return TranscriptCaps(
        record_max_bytes=self.record_max_bytes if self.record_max_bytes is not None else RECORD_MAX_BYTES,
        ...
    )
```

A cap stated as a value is used as that value; only an absent one takes the default, as the table above says.
