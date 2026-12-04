---
name: http-port
external: github:paul-gross/winter#453
depends-on:
  - epic:running-environments/service-orchestration
code:
  - winter-workspace/crates/core/src/process.rs::Invocation
  - winter-workspace/crates/core/src/process.rs::run_with
  - winter-workspace/crates/core/src/process.rs::run_in_memory
  - winter-workspace/crates/cli/src/trace.rs::tests
  - winter-workspace/crates/cli/src/main.rs::main
  - winter-workspace/crates/core/tests/support/in_process.rs::InProcess
---

# The binary's HTTP port behind `ProviderHost::http_get`

Adds `http_get` to `ProviderHost`, with `HttpGet`, `Proxies`, and `HttpError`, as
[observation-and-logs.md](../spec/observation-and-logs.md), Domain, gives them. The library opens no socket
([repository-layout.md](../../../../delivered/parallel-workspaces/component-runtime/spec/repository-layout.md), Library
rules), so the request is made by the binary's `HttpGet` port in `crates/cli/src/http.rs`. `process::Invocation` carries
the port, and the OS host that `run` builds for `Context.host`
([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Provider set) delegates `http_get` to it, so `Context.host` stays the one host. `status` is the first caller, for the
url probe of `product:tmux-observation`.

## Change

- `services/host.rs`: `ProviderHost` gains `http_get(url, timeout, proxies) -> Result<u16, HttpError>`; `HttpGet`,
  `Proxies`, and `HttpError` are declared there, `pub`, and re-exported by name from `lib.rs`.
- Every implementor of `ProviderHost` gains `http_get`:
  - the OS host of `epic:running-environments/service-orchestration`, which calls the `HttpGet` that `run_with` hands it
    from `process::Invocation`;
  - the in-memory host of that epic's unit tests, which answers the status or `HttpError` its test set for the URL,
    `HttpError::Connect` for any other URL, and records each call's URL, timeout, and `Proxies`;
  - any other implementor in the tree when this lands, answering as the in-memory host does.
- `process::Invocation` gains `http: &'a dyn HttpGet` beside `tracer`. `InProcess`, `run_in_memory`, and the invocations
  of the test module of `trace.rs` pass a port that answers `HttpError::Connect` and opens no socket.
- `crates/cli/src/http.rs` implements `HttpGet` with the blocking client of `reqwest` 0.13 over rustls with the platform
  verifier, built with `.no_proxy()`, so the process environment's proxy variables are never read and only the `Proxies`
  it is handed apply: `http` and `https` only, any other scheme `Scheme`; `timeout` bounds the whole request; up to 10
  redirects of 301, 302, 303, 307, and 308 are followed, then `TooManyRedirects`; `proxies` apply by scheme with
  `no_proxy`; it answers the final status code. `main.rs` passes it.
- `crates/cli/Cargo.toml` and `Cargo.lock` gain `reqwest` 0.13 with its blocking client.
  `context/architecture/structure.md` gains its row, counts the binary as four files, and names `http.rs` beside
  `trace.rs` as a file that opens a socket.
- `context/standards/testing.md` states the test-socket and fixture exceptions of observation-and-logs.md, Domain, in
  its lists: The trace collector adds to the sockets a test may open: in the tests of `crates/cli/src/http.rs` alone, a
  listener of the test's own on 127.0.0.1 that answers redirects, with the client side of the connections the subject
  makes to it. Its list of tests that read the environment they were started with gains the fixture of `http.rs`: the
  test's own executable, started with `HTTP_PROXY` set, as the fixtures of `trace.rs` are. Its Tiers exceptions to a
  unit test's use of the support package gain the unit tests of `crates/cli/src/http.rs`, which use `Collector` and
  `RefusedEndpoint`.
- `AGENTS.md` of `winter-workspace`, Standing rules: the sentence that allows a test the trace collector's sockets and
  no other also allows the redirecting listener of the tests of `crates/cli/src/http.rs`.

## Acceptance

- Tests of `http.rs` against a `Collector`: answering `Ok` gives `Ok(200)`; `Status(503)` gives `Ok(503)`; `Hang` with a
  0.2 s timeout gives `Timeout`. Against a held `RefusedEndpoint`: `Connect`. With no socket: `ftp://` gives `Scheme`.
- Tests of `http.rs` against the redirecting listener: a 302 to a `Collector` answering `Ok` gives `Ok(200)`; eleven
  redirects give `TooManyRedirects`.
- Tests of `http.rs`: with `Proxies` naming a `Collector` for `http`, that collector's request has the absolute target
  of the URL; with the host in `no_proxy`, the request goes to the URL's own `Collector`.
- A test of `http.rs`: its fixture, started with `HTTP_PROXY` naming a held `RefusedEndpoint`, makes a request with
  empty `Proxies` to a `Collector`, and gets `Ok(200)`, so the process environment's proxy was not read.
- Unit tests of the in-memory host: a set URL answers its status; an unset URL answers `Connect`; each call is recorded.
- A unit test in `process.rs`: `run_with` over a test `Entry` whose `run` calls `cx.host.http_get`, built as the
  `ENTRIES` tables of `parse.rs` are, answers what the invocation's `HttpGet` answers for that URL, so the OS host that
  `run_with` builds delegates to the port.
- Every existing component and executable test passes with `InProcess` and `main.rs` passing a port.
- `cargo dev gate slice` exits 0.

## Out of scope

- The OS host and `Context.host`: `epic:running-environments/service-orchestration`.
- Building `Proxies` from the snapshot and judging the status: `status`.
