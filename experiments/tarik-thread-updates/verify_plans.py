"""Independent plans in a single synthetic archive."""
import json
import tempfile
import unittest

from verify_corrections import Thread, send


class Plans(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = tmp.name + "/db"
        self.t = Thread(self.path, "owner", "session")
        send(self.t, 0, "Greenhouse north", None)
        send(self.t, 1, "Friday", 1)
        send(self.t, 2, "Greenhouse south", None)
        send(self.t, 3, "Sunday", 5)

    def test_choose(self):
        lookup = self.t.plan_packet
        choices = json.loads(lookup(512, "GREENHOUSE", with_sources=True))
        self.assertEqual(choices, {"choices": [[1, 3], [5, 7]]})
        for pair, gate, day in zip(choices["choices"], ("north", "south"), ("Friday", "Sunday")):
            data = json.loads(lookup(512, "greenhouse", selected=pair, with_sources=True))
            self.assertEqual(data, {"plan": pair, "current": [pair[1], "Human", day, 0],
                                    "superseded": [[pair[0], "Human", "Greenhouse " + gate, 0]]})

    def test_stale_after_reopen(self):
        send(self.t, 4, "Greenhouse в пятницу", 3)
        t = Thread(self.path, "owner", "session")
        for pair in ([1, 3], [5, 9], [1, 7]):
            with self.assertRaises(LookupError):
                t.plan_packet(512, "greenhouse", selected=pair)
        self.assertEqual(json.loads(t.plan_packet(512, "greenhouse"))["choices"],
                         [[1, 9], [5, 7]])
        result = json.loads(t.plan_packet(512, "ПЯТНИЦУ"))
        self.assertEqual(result["plan"], [1, 9])
        self.assertNotIn("superseded", result)

    def test_broad_lookup(self):
        for n in range(31):
            send(self.t, 20+n, "Greenhouse visit")
        with self.assertRaisesRegex(ValueError, "narrow"):
            self.t.plan_packet(4096, "greenhouse")
        with self.assertRaises(ValueError):
            self.t.plan_packet(512, "north", with_sources="false")

    def test_limits(self):
        lookup = self.t.plan_packet
        with self.assertRaises(ValueError):
            lookup(512, "north", selected=[True, 3])
        with self.assertRaises(LookupError):
            lookup(512, "north", selected=[5, 7])
        with self.assertRaises(LookupError):
            lookup(512, "Simulated")
        for topic in ("north", "greenhouse"):
            raw = lookup(512, topic, with_sources=True)
            self.assertEqual(raw, lookup(len(raw), topic, with_sources=True))
            with self.assertRaises(ValueError):
                lookup(len(raw)-1, topic, with_sources=True)
        self.t.session = "unrelated"
        with self.assertRaises(PermissionError):
            lookup(512, "north")


if __name__ == "__main__":
    unittest.main()
