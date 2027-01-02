"""Read scoped Codex token_count counters for the Phase 42 rerun (Python 3.14+)."""

import argparse
import json
import re
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from uuid import UUID


FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens",
          "reasoning_output_tokens", "total_tokens")
# Match only event metadata. task_complete may have an assistant message after it.
EVENT = re.compile(
    rb'^\{"timestamp":"([^"]+)",[^{}]*"type":"event_msg","payload":\{"type":'
    rb'"(task_started|task_complete|turn_aborted|token_count)"'
)


TOOL = re.compile(
    rb'^\{"timestamp":"[^"]+",[^{}]*"type":"response_item","payload":\{"type":'
    rb'"(?:function_call|custom_tool_call)"'
)


def validate(row):
    if not all(type(row[k]) is int and row[k] >= 0 for k in FIELDS):
        raise ValueError("Invalid token count")
    if (row["input_tokens"] + row["output_tokens"] != row["total_tokens"]
            or row["cached_input_tokens"] > row["input_tokens"]
            or row["reasoning_output_tokens"] > row["output_tokens"]):
        raise ValueError("Inconsistent cumulative counts")


def measure(lines):
    start = end = usage = None
    calls = 0
    for line in lines:
        if start and not end and TOOL.match(line):
            calls += 1
        event = EVENT.match(line)
        if not event:
            continue
        timestamp, kind = event.groups()
        if kind == b"task_started":
            if start:
                raise ValueError("Expected one turn per benchmark agent")
            start = timestamp.decode()
        elif kind == b"turn_aborted":
            raise ValueError("Aborted turn")
        elif kind == b"task_complete":
            if not usage or end:
                raise ValueError("Missing usage or duplicate completion")
            end = timestamp.decode()
        elif start and not end:
            info = json.loads(line)["payload"]["info"]
            if info and info.get("total_token_usage"):
                # Snapshots include earlier requests and may repeat at rate-limit updates.
                snapshot = {k: info["total_token_usage"][k] for k in FIELDS}
                validate(snapshot)
                if usage and any(snapshot[k] < usage[k] for k in FIELDS):
                    raise ValueError("Counter reset")
                usage = snapshot
    if not end:
        raise ValueError("Missing task completion")
    elapsed = datetime.fromisoformat(end) - datetime.fromisoformat(start)
    ms = round(elapsed.total_seconds() * 1000)
    if ms <= 0:
        raise ValueError("Invalid elapsed time")
    return dict(started_at=start, completed_at=end, elapsed_ms=ms,
                uncached_input_tokens=usage["input_tokens"] - usage["cached_input_tokens"],
                tool_calls=calls, **usage)


def collect(db, parent, agents, sessions):
    if not agents or len(set(agents)) != len(agents):
        raise ValueError("Expected unique agents")
    rows = []
    for agent in agents:
        if not re.fullmatch(r"m42(?:p(?:0[1-9]|1[0-6])|j0[1-3]|verify|meter)", agent):
            raise ValueError("Outside benchmark")
        matches = db.execute("""
            SELECT rollout_path, model, reasoning_effort, tokens_used FROM threads
            WHERE agent_path = ?
            AND json_extract(source, '$.subagent.thread_spawn.parent_thread_id') = ?
        """, (f"/root/{agent}", str(UUID(parent)))).fetchall()
        if len(matches) != 1:
            raise ValueError(f"{agent}: expected exactly one matching child")
        name, model, effort, total = matches[0]
        path = Path(name).resolve()
        if not path.is_relative_to(sessions.resolve()) or path.suffix != ".jsonl":
            raise ValueError(f"{agent}: unexpected session path")
        with path.open("rb") as stream:
            metrics = measure(stream)
        if not total or metrics["total_tokens"] != total:
            raise ValueError(f"{agent}: cumulative usage differs from thread total")
        rows.append(dict(agent=agent, model=model, reasoning_effort=effort, **metrics))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True)
    parser.add_argument("--agents", nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    home = Path.home() / ".codex"
    uri = (home / "state_5.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = collect(db, args.parent, args.agents, home / "sessions")
    with args.out.open("x", encoding="utf-8") as out:
        print(json.dumps(rows, indent=2), file=out)
