"""Reconstitution probe: statement counts, per-table and per-source breakdowns, and rows read for the
chunk-reading hub routes, over a mixed fixture. Run from a blizzard checkout, with this file's path:

    .venv/bin/python -m pytest -p no:cacheprovider -q -s --rootdir=. <path>/test_reconstitution_probe.py

Raw results are written to $PROBE_OUT, default ./reconstitution-results.json.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from typing import Any

from sqlalchemy import event

from tests.support.scaffolding import HubHarness, build_hub, ingest, report_lease

OUT = Path(os.environ.get("PROBE_OUT", "reconstitution-results.json"))

_YAML = """
name: default-delivery
entry: build
nodes:
  build:
    executor: runner
    prompt: Build it.
    judgement:
      prompt: Assess the build.
      choices:
        pass:
          description: Complete.
          to: approve-gate
        fail:
          description: Incomplete.
          to: build
  approve-gate:
    executor: runner
    judgement:
      by: human
      choices:
        approve:
          description: Ship it.
          to: done
        reject:
          description: Send back.
          to: build
"""

SRC = "/src/blizzard/"


def _table(sql: str) -> str:
    m = re.search(r"\bFROM\s+\(?\s*\"?(\w+)", sql, re.I)
    if sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE")):
        return sql.split()[0].upper() + " " + (re.search(r"(?:INTO|UPDATE|FROM)\s+\"?(\w+)", sql, re.I) or [None, "?"])[1]
    return m.group(1) if m else sql.split()[0]


def _source() -> str:
    """The api frame nearest the statement, and the first non-api blizzard frame it called."""
    frames = []
    f = sys._getframe(2)
    while f is not None:
        if SRC in f.f_code.co_filename:
            frames.append(f)
        f = f.f_back
    frames.reverse()  # outermost first
    api_idx = [i for i, fr in enumerate(frames) if "/hub/api/" in fr.f_code.co_filename]
    if not api_idx:
        return "<no api frame>: " + (frames[0].f_code.co_qualname if frames else "?")
    i = api_idx[-1]
    api = frames[i].f_code.co_qualname
    entry = frames[i + 1].f_code.co_qualname if i + 1 < len(frames) else "(direct)"
    return f"{api} -> {entry}"


def _detail_source() -> str:
    """Deeper chain: every blizzard frame below the api handler, outermost first (store helpers included)."""
    frames = []
    f = sys._getframe(2)
    while f is not None:
        if SRC in f.f_code.co_filename:
            frames.append(f.f_code.co_qualname)
        f = f.f_back
    frames.reverse()
    return " > ".join(frames[-4:])


def measure(hub: HubHarness, label: str, fn: Callable[[], Any], *, rows: bool = True) -> dict[str, Any]:
    stmts: list[tuple[str, Any, str, str]] = []

    def listener(conn, cursor, statement, parameters, context, executemany):  # noqa: ANN001
        stmts.append((statement, parameters, _source(), _detail_source()))

    event.listen(hub.engine, "before_cursor_execute", listener)
    try:
        fn()
    finally:
        event.remove(hub.engine, "before_cursor_execute", listener)
    rows_by_table: Counter[str] = Counter()
    total_rows = 0
    if rows:
        with hub.engine.connect() as conn:
            for statement, params, _, _ in stmts:
                if statement.lstrip().upper().startswith("SELECT"):
                    n = conn.exec_driver_sql(f"SELECT count(*) FROM ({statement})", params).scalar_one()
                    rows_by_table[_table(statement)] += n
                    total_rows += n
    result = {
        "label": label,
        "statements": len(stmts),
        "rows_read": total_rows if rows else None,
        "by_table": Counter(_table(s) for s, *_ in stmts).most_common(),
        "by_source": Counter(src for _, _, src, _ in stmts).most_common(),
        "rows_by_table": rows_by_table.most_common(),
        "chains": Counter(d for *_, d in stmts).most_common(),
    }
    print(f"\n=== {label}: {len(stmts)} statements, rows read {total_rows if rows else 'n/a'}")
    for src, n in result["by_source"]:
        print(f"  {n:3d}  {src}")
    print("  -- by table")
    for t, n in result["by_table"]:
        print(f"  {n:3d}  {t}")
    return result


def _usage(hub: HubHarness, chunk_id: str, node_id: str, runner: str, epoch: int, seq: int) -> None:
    payload = {
        "chunk_id": chunk_id, "node_id": node_id, "epoch": epoch, "kind": "spawn", "model": "m",
        "input_tokens": 10, "output_tokens": 5, "cache_read_tokens": 1, "cache_create_tokens": 1, "cost_usd": 0.25,
    }
    r = hub.client.post("/api/fleet/events",
                        json={"runner_id": runner, "facts": [{"seq": seq, "kind": "usage.recorded", "payload": payload}]})
    assert r.status_code == 200, r.text
    assert not r.json().get("rejected"), r.text


def _fact(hub: HubHarness, runner: str, seq: int, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    r = hub.client.post("/api/fleet/events", json={"runner_id": runner, "facts": [{"seq": seq, "kind": kind, "payload": payload}]})
    assert r.status_code == 200, r.text
    return r.json()


def _complete(hub: HubHarness, chunk_id: str, node_id: str, runner: str, epoch: int, choice: str) -> None:
    r = hub.client.post(f"/api/fleet/chunks/{chunk_id}/completions",
                        json={"choice": choice, "epoch": epoch, "runner_id": runner, "from_node_id": node_id, "artifacts": []})
    assert r.status_code == 200, r.text


class Fixture:
    def __init__(self, hub: HubHarness) -> None:
        self.hub = hub
        g = hub.client.post("/api/graphs", json={"definition_yaml": _YAML})
        assert g.status_code == 201, g.text
        self.build = next(n["node_id"] for n in g.json()["nodes"] if n["name"] == "build")
        self.roles: dict[str, str] = {}
        self.seq: dict[str, int] = {}

    def tick(self) -> None:
        self.hub.clock.advance(timedelta(minutes=1))

    def next_seq(self, runner: str) -> int:
        self.seq[runner] = self.seq.get(runner, 0) + 1
        return self.seq[runner]

    def claimed(self, i: int) -> tuple[str, str]:
        hub = self.hub
        chunk_id = ingest(hub, [{"source": "default", "ref": str(i)}])
        self.tick()
        runner = f"r{i}"
        r = hub.client.post("/api/fleet/routes", json={"chunk_id": chunk_id, "runner_id": runner, "workspace_id": f"w{i}", "environment_ids": ["e1"]})
        assert r.status_code == 201, r.text
        report_lease(hub, chunk_id, epoch=1, seq=self.next_seq(runner), runner_id=runner)
        self.tick()
        return chunk_id, runner

    def history(self, chunk_id: str, runner: str, loops: int, usage_per_epoch: int) -> int:
        """``loops`` fail-loops on build, each a fresh epoch, with usage rows; returns the epoch now current."""
        epoch = 1
        for _ in range(loops):
            for _ in range(usage_per_epoch):
                _usage(self.hub, chunk_id, self.build, runner, epoch, self.next_seq(runner))
                self.tick()
            _complete(self.hub, chunk_id, self.build, runner, epoch, "fail")
            self.tick()
            epoch += 1
            report_lease(self.hub, chunk_id, epoch=epoch, seq=self.next_seq(runner), runner_id=runner)
            self.tick()
        for _ in range(usage_per_epoch):
            _usage(self.hub, chunk_id, self.build, runner, epoch, self.next_seq(runner))
            self.tick()
        return epoch

    def seed(self, n: int, loops: int, usage_per_epoch: int) -> None:
        hub = self.hub
        for i in range(n):
            role = ["ready", "running", "paused", "restarted", "gate", "question", "escalated", "done", "stopped", "running"][i % 10]
            if role == "ready":
                cid = ingest(hub, [{"source": "default", "ref": str(i)}])
                self.tick()
                self.roles[cid] = role
                continue
            cid, runner = self.claimed(i)
            epoch = self.history(cid, runner, loops, usage_per_epoch)
            if role == "paused":
                assert hub.client.post(f"/api/fleet/chunks/{cid}/pause").status_code == 202
            elif role == "restarted":
                assert hub.client.post(f"/api/chunks/{cid}/restart", json={}).status_code == 202
            elif role == "gate":
                _complete(hub, cid, self.build, runner, epoch, "pass")
            elif role == "question":
                ack = _fact(hub, runner, self.next_seq(runner), "question.asked",
                            {"chunk_id": cid, "question_id": f"q_{i}", "epoch": epoch, "question": "which?"})
                assert not ack.get("rejected"), ack
            elif role == "escalated":
                ack = _fact(hub, runner, self.next_seq(runner), "escalation.recorded",
                            {"chunk_id": cid, "epoch": epoch, "takeover_command": "cd env && claude --resume s"})
                assert not ack.get("rejected"), ack
            elif role == "done":
                r = hub.client.post(f"/api/chunks/{cid}/complete", json={})
                assert r.status_code in (200, 202), r.text
            elif role == "stopped":
                r = hub.client.post(f"/api/chunks/{cid}/stop", json={})
                assert r.status_code in (200, 202), r.text
            self.tick()
            self.roles[cid] = role


def _row_counts(hub: HubHarness) -> dict[str, int]:
    tables = ["chunks", "transitions", "lease_facts", "usage_facts", "route_created", "route_released", "route_token_minted",
              "chunk_restarts", "chunk_pause_facts", "decisions", "questions", "escalations", "epoch_owners",
              "chunk_promoted", "chunk_stopped", "chunk_completed", "chunk_work_refs", "graph_nodes"]
    out = {}
    with hub.engine.connect() as conn:
        for t in tables:
            out[t] = conn.exec_driver_sql(f"SELECT count(*) FROM {t}").scalar_one()
    return out


def run(tmp_path: Path, name: str, n: int, loops: int, usage_per_epoch: int) -> dict[str, Any]:
    hub = build_hub(tmp_path)
    fx = Fixture(hub)
    fx.seed(n, loops, usage_per_epoch)
    out: dict[str, Any] = {"fixture": {"n": n, "loops": loops, "usage_per_epoch": usage_per_epoch,
                                       "roles": Counter(fx.roles.values()), "rows": _row_counts(hub)}}
    listing = hub.client.get("/api/chunks").json()["chunks"]
    out["fixture"]["statuses"] = Counter(c["status"] for c in listing)
    print(f"\n##### fixture {name}: {json.dumps(out['fixture'], default=dict)}")

    def get(url: str) -> Callable[[], None]:
        def f() -> None:
            r = hub.client.get(url)
            assert r.status_code == 200, (url, r.text)
        return f

    # Warm: one pass of every read so lazy caches (graphs, sources, runner presence) are filled before measuring.
    by_role = {role: cid for cid, role in fx.roles.items()}
    running = by_role["running"]
    ids = list(fx.roles)
    status_q = "&".join(f"chunk_id={c}" for c in ids)
    routes = [
        ("GET /api/chunks", "/api/chunks"),
        ("GET /api/chunks?board_window=true", "/api/chunks?board_window=true"),
        ("GET /api/chunk-counts", "/api/chunk-counts"),
        ("GET /api/chunk-counts?done_since=...", "/api/chunk-counts?done_since=2020-01-01T00:00:00Z"),
        ("GET /api/chunks/{id} (running)", f"/api/chunks/{running}"),
        ("GET /api/chunks/{id} (gate)", f"/api/chunks/{by_role['gate']}"),
        ("GET /api/fleet/chunks/{id} (running)", f"/api/fleet/chunks/{running}"),
        ("GET /api/fleet/chunks/{id}/envelope (running)", f"/api/fleet/chunks/{running}/envelope"),
        (f"GET /api/fleet/chunk-statuses ({len(ids)} ids)", f"/api/fleet/chunk-statuses?{status_q}"),
        ("GET /api/fleet/chunk-statuses (1 id)", f"/api/fleet/chunk-statuses?chunk_id={running}"),
    ]
    for _, url in routes:
        get(url)()
    out["routes"] = {label: measure(hub, f"[{name}] {label}", get(url)) for label, url in routes}

    # POST completions on the running chunk (fail loop: build -> build). Rows re-counted after the write.
    runner = f"r{list(fx.roles).index(running)}"
    epoch = 1 + loops

    def complete() -> None:
        _complete(hub, running, fx.build, runner, epoch, "fail")

    out["routes"]["POST /api/fleet/chunks/{id}/completions (fail loop)"] = measure(
        hub, f"[{name}] POST completions", complete, rows=False
    )
    return out


def test_probe(tmp_path: Path) -> None:
    results = {}
    for name, n, loops, upe in [("A_n20_l0_u0", 20, 0, 0), ("B_n20_l3_u3", 20, 3, 3), ("C_n40_l3_u3", 40, 3, 3)]:
        (tmp_path / name).mkdir()
        results[name] = run(tmp_path / name, name, n, loops, upe)
    OUT.write_text(json.dumps(results, indent=1, default=dict))
