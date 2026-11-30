---
name: capture-writer
external: github:paul-gross/winter#454
depends-on:
  - epic:running-environments/service-orchestration
---

# The hidden `service tmux-log-writer` command

Adds the capture writer of [observation-and-logs.md](../spec/observation-and-logs.md), Capture writer: the hidden
command, `WriterArgs`, the `LogFiles` port with `OsLogFiles` in `files.rs`, and `run_writer`. It replaces the
reference's `logwriter.py` under `decision:rust-replacement` and delivers the persistent timestamped file logs and their
rotation of `product:tmux-observation`, under `engineering:tmux-capture-boundaries`. `max_rotations = 0` disabling
rotation is a registered deviation under `decision:running-environments/provider-tmux/log-mode-support`. The hidden node
overtakes the tree and the counts of
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md) as
observation-and-logs.md, Domain, states.

## Change

- `crates/core/src/commands/service/tmux_log_writer.rs` registers `hidden: true`: the log file positional,
  `--rotate-size` defaulting to `10485760`, `--max-rotations` defaulting to `5`. A usage error exits 2. It reads no
  configuration and discovers no root.
- `files.rs` gains `LogFiles` and `OsLogFiles`; an in-memory `LogFiles` serves the unit tests.
- `run_writer`: at start, the parent directories are created, and the file is rotated when `max_rotations > 0` and it is
  non-empty. Per line read up to and including `"\n"`: the line is echoed to stdout, UTF-8 decoded with replacement, and
  flushed; the entry `<ts>\t<line>\n` is appended and flushed, `ts` in UTC as `%Y-%m-%dT%H:%M:%S.<6 digits>Z`; rotation
  before and after the write as the row gives it.
- Rotation deletes `<file>.<max>`, renames `<file>.<n>` to `<file>.<n+1>` from `max-1` down to 1, and renames `<file>`
  to `<file>.1`. With `max_rotations = 0` the file is never rotated.
- End of input exits 0. SIGINT is not deferred; SIGTERM keeps its default disposition. An echo or write failure closes
  the file and exits 1. Only the named file and its segments are written or removed.
- The clock is the `now` of `Context`'s `host`.
- `context/architecture/structure.md`'s `files.rs` row names `LogFiles`. The command has no topic, being hidden.

## Acceptance

- Unit tests of `run_writer` over the in-memory `LogFiles` and a fixed clock: the entry is
  `2026-01-02T03:04:05.000006Z\tline\n`; each line is echoed and flushed before the next is read; a last line without
  `"\n"` is written; invalid UTF-8 is echoed with replacement.
- Unit tests of rotation: with a rotate size of 100, an entry that would pass it rotates first; an entry longer than the
  limit on its own rotates after its write; with `max_rotations = 2`, three rotations leave `<file>`, `.1`, and `.2` and
  delete the oldest; with `0`, nothing rotates and a start appends; a start rotates a non-empty existing file.
- A unit test: an echo failure closes the file and answers an error, which the command ends with exit 1.
- Component tests through `InProcess`: the command with stdin of two lines writes two entries to the named file and
  exits 0; `service --help` does not list it; a call without the positional exits 2.
- `cargo dev gate slice` exits 0.

## Out of scope

- Piping a service's output through the writer: `launch-environment`. Reading the file back: `logs`.
