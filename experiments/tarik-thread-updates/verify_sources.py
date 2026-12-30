"""Paired counterexamples for abbreviated corrections, all synthetic."""
import json
import tempfile
import unittest

from verify_corrections import Thread, send


class Sources(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name

    def build(self, gate):
        t = Thread(self.root + "/" + gate, "owner", "session")
        send(t, 0, f"Greenhouse: meet at the {gate} gate on Thursday at three.")
        send(t, 1, "Friday instead of Thursday.", 1)
        send(t, 2, "Всё-таки в пять.", 3)
        for i in range(3, 16):
            send(t, i, "Other notes." * 12)
        return t

    def test_distinguish_locations(self):
        a, b = self.build("north"), self.build("south")
        self.assertEqual(a.history_packet(512, "greenhouse"),
                         b.history_packet(512, "greenhouse"))
        for gate, t in (("north", a), ("south", b)):
            archive = t.search()
            for term in ("greenhouse", "FRIDAY", "ПЯТЬ"):
                packet = t.history_packet(512, term, with_sources=True)
                self.assertLessEqual(len(packet), 512)
                data = json.loads(packet)
                self.assertEqual(data["replacement"], [1, 5])
                old = data["superseded"]
                self.assertEqual([q[0] for q in old], [1, 3])
                self.assertIn(gate + " gate", old[0][2])
                self.assertIn("Friday", old[1][2])
                self.assertEqual(data["quotes"][0][2], "Всё-таки в пять.")
                self.assertFalse({1, 3} & {q[0] for q in data["quotes"]})
                self.assertEqual(data["omitted"] + len(data["quotes"]) + len(old), 32)
            self.assertEqual(t.search(), archive)

    def test_no_partial_chain(self):
        empty = Thread(self.root + "/empty", "owner", "session")
        with self.assertRaises(LookupError):
            empty.history_packet(512, "missing", with_sources=True)
        t = self.build("west")
        with self.assertRaisesRegex(ValueError, "source chain exceeds"):
            t.history_packet(125, "greenhouse", with_sources=True)
        with self.assertRaises(LookupError):
            t.history_packet(512, "missing", with_sources=True)
        with self.assertRaises(ValueError):
            t.history_packet(512, " ", with_sources=True)

    def test_unedited(self):
        t = self.build("east")
        data = json.loads(t.history_packet(512, "notes", with_sources=True))
        self.assertNotIn("superseded", data)
        self.assertEqual(data["quotes"][-2][0], 31)
        with self.assertRaisesRegex(ValueError, "topic match exceeds"):
            t.history_packet(125, "notes", with_sources=True)


if __name__ == "__main__":
    unittest.main()
