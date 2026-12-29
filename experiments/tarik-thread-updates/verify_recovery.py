"""Crash and replay tests for the offline SQLite bridge. Run as a script."""
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from contextlib import closing

from bridge import Thread, STEPS

CTX = mp.get_context("spawn")
ARGS = ("job", "Tarik", "openai/gpt-4.1-mini", "synthetic")


def thread(path):
    return Thread(path, "fixture", "local")


def operation(t, action):
    if action == "send":
        t.send(*ARGS, start=0)
    elif action == "stop":
        t.stop("job")
    elif action == "tick":
        t.tick(99)
    else:
        raise ValueError(action)


def worker(path, action, cut, gate):
    t = thread(path)
    if gate:
        gate.wait(timeout=10)
    if cut == "before":
        insert = t._insert

        def crash(db, *args):
            if action == "send" and args[0] == "human:job":
                return insert(db, *args)
            if action == "send" and args[0] == "reply:job":
                os._exit(71)  # between the two event writes
            insert(db, *args)
            # Exit before Python can unwind the transaction context.
            if not db.in_transaction:
                raise RuntimeError("missing transaction")
            os._exit(71)

        t._insert = crash
    operation(t, action)
    if cut == "after":
        os._exit(72)  # committed, caller received no acknowledgement


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = str(Path(tmp.name) / "test.sqlite")
        self.t = thread(self.path)

    def run_workers(self, *actions, cut=None):
        gate = CTX.Barrier(len(actions)) if len(actions) > 1 else None
        jobs = [CTX.Process(target=worker, args=(self.path, a, cut, gate))
                for a in actions]
        try:
            for p in jobs:
                p.start()
            for p in jobs:
                p.join(15)
                self.assertEqual(p.exitcode, {"before": 71, "after": 72, None: 0}[cut])
        finally:
            for p in jobs:
                if p.is_alive():
                    p.kill()
                    p.join()

    def state(self):
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
            events = [r[0] for r in db.execute("SELECT event FROM events ORDER BY seq")]
            return events, db.execute("SELECT job,active FROM activities").fetchall()

    def check_cut(self, action, cut):
        if action != "send":
            operation(self.t, "send")
        before = self.state()
        base = ["human:job", "reply:job"]
        updates = [f"update:job:{i+1}" for i in range(len(STEPS))]
        extra = {"send": [], "tick": updates, "stop": ["stop:job"]}[action]
        expected = base + extra, [("job", int(action == "send"))]
        self.run_workers(action, cut=cut)
        self.assertEqual(self.state(), before if cut == "before" else expected)
        self.run_workers(action, action)
        self.assertEqual(self.state(), expected)
        if action == "stop":
            operation(thread(self.path), "send")
            operation(thread(self.path), "tick")
            self.assertEqual(self.state(), expected)

    def test_stop_races_due_updates(self):
        operation(self.t, "send")
        self.t.tick(3)
        self.run_workers("stop", "tick")
        events, jobs = self.state()
        self.assertEqual(jobs, [("job", 0)])
        base = ["human:job", "reply:job"]
        self.assertIn(events, [base + ["update:job:1", "stop:job"],
                               base + [f"update:job:{i+1}" for i in range(len(STEPS))]])
        self.run_workers("tick", "stop")
        self.assertEqual(self.state(), (events, jobs))


for action in ("send", "tick", "stop"):
    for cut in ("before", "after"):
        setattr(Recovery, f"test_{action}_{cut}_commit",
                lambda self, a=action, c=cut: self.check_cut(a, c))

if __name__ == "__main__":
    unittest.main()
