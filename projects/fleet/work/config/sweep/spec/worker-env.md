# Worker environment

## Domain

```toml
# blizzard-host.toml — both keys session lifetime, writable in the runner record like worker.env_passthrough.
[[runner]]
[runner.worker]
env_passthrough = ["GH_TOKEN"]
env = { PYTEST_XDIST_AUTO_NUM_WORKERS = "4" }   # OPEN_TABLE of string values
env_file = "/etc/blizzard/worker.env"           # absolute path; KEY=VALUE lines, '#' comments, no expansion
```

```python
# runner/process/child_env.py
@dataclass(frozen=True)
class AllowlistedEnv:
    passthrough: tuple[str, ...]
    path_prepend: tuple[str, ...]
    shell: str
    values: Mapping[str, str]        # from worker.env
    env_file: Path | None            # from worker.env_file, read at each launch

    def variables(self) -> dict[str, str]:
        # Built in this order; a later step overrides an earlier one for the same name.
        # 1. BASE_ALLOWLIST_VARS and LC_* from the daemon's environment, as today
        # 2. passthrough names from the daemon's environment, as today
        # 3. env_file values
        # 4. worker.env values
        # 5. PATH composed from path_prepend, as today
        ...


# Names refused in worker.env and env_file (engineering:worker-env-refusals):
REFUSED = (
    "PATH",                 # set through path_prepend
    "CLAUDE_CODE_SHELL",    # set through worker.shell
)
REFUSED_PREFIXES = ("BLIZZARD_", "WINTER_OTEL_")
MODEL_OVERRIDES = re.compile(r"^ANTHROPIC_(\w+_)?MODEL$")  # override the model a resumed session restores
# OTEL_* is refused while runner tracing is on, matching dropped_otel_passthrough.
```

`worker.env` is judged at the runner record's write and at boot through the parse, so a refused name is a refused write
naming the key. `env_file` is read at each launch: an unreadable file or a refused name in it fails the launch as a
spawn failure naming the file and line. A `MODEL_OVERRIDES` name in `env_passthrough`, accepted today, is dropped with a
startup warning, as an `OTEL_*` name is, rather than refused, so an existing host file still loads.

The values reach every launch through `RunnerConfig.worker_env(tracing)` and `HarnessSettings.worker_env`, which is part
of the harness assembly key, so a write builds a new harness set and the next launch takes it; a running session keeps
the environment it launched with (`SessionEnvironment.capture`).
