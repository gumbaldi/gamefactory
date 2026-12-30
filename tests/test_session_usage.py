"""Offline session reader fixtures. No access to real home directories."""
from contextlib import redirect_stdout
from datetime import date
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import session_usage


class UsageTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.meta = {"type": "session_meta", "payload": {"cwd": "/game", "id": "abc",
                     "parent_thread_id": "parent"}}

    def write(self, name, *rows):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))

    def read(self, sessions=False):
        output = io.StringIO()
        with redirect_stdout(output):
            session_usage.report("/game", date(2026, 12, 2), sessions, self.root, self.root)
        return output.getvalue()

    def sample(self, total, day=2):
        return {"timestamp": f"2026-12-0{day}T01:00:00Z", "type": "event_msg",
                "payload": {"type": "token_count", "info": {
                    "total_token_usage": {"total_tokens": total},
                    "last_token_usage": {"input_tokens": 15, "cached_input_tokens": 10,
                                         "output_tokens": 5, "reasoning_output_tokens": 3,
                                         "total_tokens": 20}}}}

    def test_codex_resumes_repeats_and_model_changes(self):
        rows = [self.meta, {"type": "turn_context", "payload": {"model": "one", "effort": "low"}},
                self.sample(20, 1), self.sample(20), self.sample(40),
                {"type": "turn_context", "payload": {"model": "two"}}, self.sample(60)]
        for name in ("sessions/a.jsonl", "sessions/b.jsonl"):
            self.write(name, *rows)
        output = self.read(True)
        self.assertIn("Codex\tworker\tone\tlow\tabc\t1\t1\t5\t10\t5", output)
        self.assertIn("two\t?", output)
        self.assertIn("= 40 tokens", output)
        self.assertNotIn("Warning", output)

    def test_prefer_actual_responses_without_counting_forked_history(self):
        def event(thread):
            return {"type": "token_usage_record", "timestamp": "2026-12-02T00:00:00Z",
                    "payload": {"thread_id": thread, "model": "actual", "response_id": thread,
                                "usage": {"input_tokens": 15, "output_tokens": 2}}}
        self.write("sessions/log.jsonl", self.meta, event("parent"), event("abc"), event("abc"),
                   self.sample(20))
        output = self.read()
        self.assertIn("actual", output)
        self.assertIn("= 17 tokens", output)

    def test_claude_blocks_and_cache_creation(self):
        def reply(tokens):
            return {"type": "assistant", "timestamp": "2026-12-02T00:00:00Z", "cwd": "/game",
                    "agentId": "expert", "message": {"id": "reply", "model": "three",
                    "content": "private text", "usage": {"input_tokens": 4,
                    "cache_creation_input_tokens": 6, "cache_read_input_tokens": 8,
                    "output_tokens": tokens}}}
        self.write("projects/-game/subagents/c.jsonl", reply(1), reply(7), reply(2),
                   dict(reply(50), cwd="/other"))
        output = self.read()
        self.assertIn("Claude\tworker\tthree\t?\t1\t1\t10\t8\t7", output)
        self.assertNotIn("private", output)
        self.assertIn("= 25 tokens", output)

    def test_gaps_and_partial_log(self):
        self.meta["payload"]["source"] = {"subagent": {"other": "guardian"}}
        self.write("sessions/log.jsonl", self.meta, self.sample(80), self.sample(10))
        with (self.root / "sessions/log.jsonl").open("a") as stream:
            stream.write('{"unfinished"')
        output = self.read()
        for value in ("system", "= 20 tokens", "counter gaps", "decreasing", "invalid rows"):
            self.assertIn(value, output)

    def test_other_project_excluded(self):
        self.meta["payload"]["cwd"] = "/game-other"
        self.write("sessions/log.jsonl", self.meta, self.sample(20))
        self.assertIn("No matching", self.read())
