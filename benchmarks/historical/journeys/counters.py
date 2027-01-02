"""Read only counters and task times for assigned sessions."""
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path
from statistics import mean
from uuid import UUID

from kickoff import HERE, p
import review

sys.path.insert(0, str(HERE.parent / "metered"))
import meter
from replay import summarize

ROLES = {"designers": tuple(p.assignments()), "judges": review.JUDGES}


def collect(parent, ids):
    home = Path.home() / ".codex"
    uri = (home / "state_5.sqlite").as_uri() + "?mode=ro"
    rows = []
    with closing(sqlite3.connect(uri, uri=True)) as db:
        for pid in ids:
            if pid not in (*ROLES["designers"], *ROLES["judges"], "watch"):
                raise ValueError("Outside benchmark")
            agent = "m43" + pid
            matches = db.execute("""
                SELECT rollout_path, model, reasoning_effort, tokens_used FROM threads
                WHERE agent_path = ?
                AND json_extract(source, '$.subagent.thread_spawn.parent_thread_id') = ?
            """, (f"/root/{agent}", str(UUID(parent)))).fetchall()
            if len(matches) != 1:
                raise ValueError(f"{agent}: expected exactly one matching child")
            name, model, effort, total = matches[0]
            path = Path(name).resolve()
            if not path.is_relative_to((home / "sessions").resolve()) or path.suffix != ".jsonl":
                raise ValueError(f"{agent}: unexpected session path")
            with path.open("rb") as stream:
                metrics = meter.measure(stream)
            if not total or metrics["total_tokens"] != total:
                raise ValueError(f"{agent}: cumulative usage differs from thread total")
            rows.append(dict(agent=agent, model=model, reasoning_effort=effort, **metrics))
    return rows


def sessions(rows, ids):
    result = {row["agent"]: row for row in rows}
    if len(result) != len(rows) or set(result) != {"m43" + k for k in ids}:
        raise ValueError("Missing, duplicated or unexpected sessions")
    for row in rows:
        meter.validate(row)
        duration = datetime.fromisoformat(row["completed_at"]) - datetime.fromisoformat(row["started_at"])
        if row["elapsed_ms"] <= 0 or row["elapsed_ms"] != round(duration.total_seconds()*1000):
            raise ValueError("Invalid duration")
        if row["uncached_input_tokens"] != row["input_tokens"] - row["cached_input_tokens"]:
            raise ValueError("Invalid cache split")
        if type(row["tool_calls"]) is not int or row["tool_calls"] < 0 or not row["total_tokens"]:
            raise ValueError("Invalid calls or usage")
    return {k: result["m43" + k] for k in ids}


def report(results):
    designers, judges = [sessions(p.read(HERE / "evidence" / f"{role}.json"), ids)
                         for role, ids in ROLES.items()]
    arms = {}
    for arm in "ABCD":
        ids = [pid for pid, pair in p.assignments().items() if pair["arm"] == arm]
        group = summarize([designers[k] for k in ids])
        points = sum(mean(results["scores"][k].values()) for k in ids)
        minutes = group["elapsed_ms"]["total"] / 60000
        arms[arm] = dict(**group, quality=points / len(ids),
                         points_per_minute=points / minutes,
                         points_per_1k=points * 1000 / group["total_tokens"]["total"],
                         designs_per_hour=len(ids) * 60 / minutes)
    return dict(groups=arms, designers=summarize(list(designers.values())),
                judges=summarize(list(judges.values())))


if __name__ == "__main__":
    parent, role = sys.argv[1:]
    if role == "pilot":
        print(collect(parent, ["watch"]))
    else:
        rows = collect(parent, ROLES[role])
        sessions(rows, ROLES[role])
        p.write(HERE / "evidence" / f"{role}.json", rows)
