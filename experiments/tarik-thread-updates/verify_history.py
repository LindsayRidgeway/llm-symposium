"""Offline text-history regression checks with synthetic messages."""
import json
import tempfile
import unittest

from bridge import Thread


class History(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = tmp.name + "/archive"
        self.t = Thread(self.path, "owner", "session")

    def send(self, i, text):
        self.t.send(str(i), "Tarik", "openai/gpt-4.1-mini", text)

    def test_search(self):
        text = "МОСКВА / Straße / Cafe\u0301 / 100%_"
        self.send(0, text)
        for term in ("москва", "STRASSE", "CAFÉ", "%_"):
            self.assertEqual([row[3] for row in self.t.search(term)], [text])
        self.assertEqual(self.t.search("100__"), [])

    def test_browse_during_append(self):
        self.assertEqual(self.t.search_page(), ([], None))
        for i in range(12):
            self.send(i, f"Straße {i}" if i % 2 else "elsewhere")
        expected = self.t.search("STRASSE")[::-1]
        rows, cursor = self.t.search_page("STRASSE", limit=2)
        self.assertEqual(rows, expected[:2])
        self.send(12, "Straße new")
        reopened = Thread(self.path, "owner", "session")
        for offset in (2, 4):
            self.assertEqual(cursor, rows[-1][0])
            page, cursor = reopened.search_page("STRASSE", before=cursor, limit=2)
            self.assertEqual(page, expected[offset:offset+2])
            rows.extend(page)
        self.assertIsNone(cursor)
        self.assertEqual(rows, expected)
        self.assertEqual(reopened.search_page("STRASSE")[0][0][3], "Straße new")
        self.assertEqual(reopened.search_page("%_"), ([], None))

    def test_page_bounds_and_binding(self):
        for value in (0, -1, True, 1.5, "1", 2**63):
            with self.assertRaises(ValueError):
                self.t.search_page(before=value)
        for value in (True, 0, 51, 1.5):
            with self.assertRaises(ValueError):
                self.t.search_page(limit=value)
        self.t.session = "other"
        with self.assertRaises(PermissionError):
            self.t.search_page()

    def test_long_thread(self):
        self.send(0, "МОСКВА first")
        self.send(1, "Москва correction")
        for i in range(2, 102):
            self.send(i, '🌲"\n' * 50)
        before = self.t.search()
        packet = self.t.history_packet(640, "МОСКВА")
        self.assertLessEqual(len(packet), 640)
        data = json.loads(packet)
        seq = [q[0] for q in data["quotes"]]
        self.assertEqual(seq, sorted(set(seq)))
        self.assertEqual(seq[0], 3)
        self.assertEqual(seq[-1], 204)
        self.assertEqual(data["omitted"], 204-len(seq))
        for q in data["quotes"]:
            self.assertEqual(q[2], before[q[0]-1][3])
        again = Thread(self.path, "owner", "session")
        self.assertEqual(again.history_packet(640, "москва"), packet)
        self.assertEqual(again.search(), before)
        self.assertEqual(len(again.search("москва")), 2)

    def test_exact_budget(self):
        self.assertEqual(json.loads(self.t.history_packet(100))["quotes"], [])
        self.send(0, "🌲" * 100)
        packet = self.t.history_packet(150)
        self.assertEqual(self.t.history_packet(len(packet)), packet)
        with self.assertRaisesRegex(ValueError, "latest event"):
            self.t.history_packet(len(packet)-1)

    def test_binding(self):
        self.t.session = "other"
        with self.assertRaises(PermissionError):
            self.t.history_packet(640, "anything")


if __name__ == "__main__":
    unittest.main()
