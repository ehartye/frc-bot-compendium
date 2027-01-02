import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

import meter


def event(kind, sec=1, **extra):
    item = dict(timestamp=f"2027-01-01T00:00:{sec:02}.000Z",
                type="response_item" if kind.endswith("_call") else "event_msg",
                payload=dict(type=kind, **extra))
    return json.dumps(item, separators=(",", ":")).encode() + b"\n"


def snapshot(n, **changes):
    counts = dict(input_tokens=10*n, cached_input_tokens=5*n,
                  output_tokens=3*n, reasoning_output_tokens=n, total_tokens=13*n)
    counts.update(changes)
    return event("token_count", info=dict(total_token_usage=counts))


START = event("task_started")
END = event("task_complete", 4, last_agent_message="private")
RUN = [START, snapshot(1), event("custom_tool_call", input="private"),
       event("function_call"), snapshot(2), snapshot(2), END]


class MeterTest(unittest.TestCase):
    def test_invalid(self):
        for run in [RUN[:-1], RUN*2, [START, END], [START, event("turn_aborted")],
                    [START, snapshot(2), snapshot(1), END],
                    [START, snapshot(1, total_tokens=18), END],
                    [START, snapshot(1, reasoning_output_tokens=4), END],
                    [START, snapshot(1, cached_input_tokens=11), END],
                    [START, snapshot(1, cached_input_tokens=False), END]]:
            with self.assertRaises(ValueError):
                meter.measure(run)

    def test_scope_and_usage(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        sessions = Path(temp.name)
        file = sessions / "run.jsonl"
        file.write_bytes(b"".join(RUN))
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE threads (agent_path, source, rollout_path, model, "
                   "reasoning_effort, tokens_used)")
        parent = str(uuid4())

        def insert(pid, path):
            source = json.dumps(dict(subagent=dict(thread_spawn=dict(parent_thread_id=pid))))
            db.execute("INSERT INTO threads VALUES (?,?,?,?,?,?)",
                       ("/root/m42p01", source, str(path), "mock", "medium", 26))

        insert(str(uuid4()), sessions / "unrelated.jsonl")
        insert(parent, file)
        rows = meter.collect(db, parent, ["m42p01"], sessions)
        self.assertNotIn("private", str(rows))
        row, = rows
        self.assertEqual(row["total_tokens"], 26)
        self.assertEqual(row["uncached_input_tokens"], 10)
        self.assertEqual(row["elapsed_ms"], 3000)
        self.assertEqual(row["tool_calls"], 2)
        for names in [["m42p01"]*2, ["m42p02"], ["other"]]:
            with self.assertRaises(ValueError):
                meter.collect(db, parent, names, sessions)
        db.execute("UPDATE threads SET tokens_used = 25")
        with self.assertRaisesRegex(ValueError, "thread total"):
            meter.collect(db, parent, ["m42p01"], sessions)
        insert(parent, file)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            meter.collect(db, parent, ["m42p01"], sessions)


if __name__ == "__main__":
    unittest.main()
