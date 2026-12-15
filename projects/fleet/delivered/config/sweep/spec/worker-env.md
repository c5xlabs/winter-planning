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
    env_file: Path | None            # from worker.env_file

    @property
    def variables(self) -> dict[str, str]:
        # Unchanged: the tool profile, which worktree git, node checks, version probes, and the host's own tool
        # children use, so none of them sees worker.env or reads env_file.
        # 1. BASE_ALLOWLIST_VARS and LC_* from the daemon's environment
        # 2. passthrough names from the daemon's environment
        # 3. PATH composed from path_prepend
        ...

    def worker_overlay(self) -> dict[str, str]:
        # The worker-only layer: env_file values, then worker.env values over them. Reads env_file.
        ...


# runner/harness/session_settings.py
@dataclass(frozen=True)
class SessionEnvironment:
    pairs: tuple[tuple[str, str], ...]           # variables, as today
    shell: str
    overlay: tuple[tuple[str, str], ...]         # worker_overlay(), read once at capture

    @classmethod
    def capture(cls, env: AllowlistedEnv) -> "SessionEnvironment": ...   # reads env_file here, at launch
    # worker() applies pairs, then overlay, then the shell and the per-spawn identity; tool() applies pairs only.
```

A worker launched through any adapter takes its environment from `SessionEnvironment.capture`, so `env_file` is read
once per worker launch and a running session keeps the environment it launched with.

### Refused names

`worker.env` and `env_file` refuse every name the runner writes into a worker's environment itself
(`engineering:worker-env-refusals`), since the runner's own value would silently replace the operator's:

```python
REFUSED = (
    "PATH",                    # composed from path_prepend
    CLAUDE_CODE_SHELL_VARIABLE,
    *OPENCODE_CONFIG_VARIABLES,  # runner/harness/opencode/section.py: OPENCODE_CONFIG, _CONTENT, _DIR
    *RUNNER_OWNED_NAMES,         # runner/harness/claude_code/telemetry.py: the telemetry and receiver names
)
REFUSED_PREFIXES = ("BLIZZARD_", "WINTER_OTEL_")  # BLIZZARD_ covers the per-spawn identity (Adapter.identity_env)
MODEL_OVERRIDES = re.compile(r"^ANTHROPIC_(\w+_)?MODEL$")  # override the model a resumed session restores
# OTEL_* is accepted at write and dropped with a warning at each launch while runner tracing is on, as
# dropped_otel_passthrough drops it from env_passthrough, since tracing can be switched on after the write.
```

The list is the union of the layers the runner writes, each imported from the module that writes it, so a name the
runner starts writing is refused without a second edit.

`worker.env` is judged at the runner record's write and at boot through the parse, so a refused name is a refused write
naming the key. `env_file` is read at each worker launch. An unreadable file fails the spawn naming the path; a refused
name in the file fails the spawn naming the path and line.

A `MODEL_OVERRIDES` name in `env_passthrough`, accepted today, is dropped with a startup warning, as an `OTEL_*` name
is, rather than refused, so an existing host file still loads. A record write adding one is accepted and dropped the
same way, so no write accepted today is refused.
