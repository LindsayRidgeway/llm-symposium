"""Synthetic correction chains and optional local tokenizer comparison."""
import json
import subprocess
import sys
import tempfile
import unittest

from bridge import Thread


def send(t, key, body, old=None):
    t.send(str(key), "Tarik", "openai/gpt-4.1-mini", body, corrects=old)


def scenario(path):
    t = Thread(path, "owner", "session")
    send(t, 0, "Meet at the greenhouse at three.")
    send(t, 1, "Correction: four instead.", 1)
    send(t, 2, "Всё-таки в пять.", 3)
    for n in range(3, 53):
        send(t, n, "Notes on soil." * 10)
    return t


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = tmp.name + "/db"

    def test_reopen(self):
        t = scenario(self.path)
        before = t.search()
        t = Thread(self.path, "owner", "session")
        packet = t.history_packet(512, "greenhouse")
        data = json.loads(packet)
        self.assertLessEqual(len(packet), 512)
        self.assertEqual(data["replacement"], [1, 5])
        self.assertEqual(data["quotes"][0][2], "Всё-таки в пять.")
        self.assertEqual(t.search(), before)
        self.assertEqual(t.search("greenhouse")[0][0], 1)

    def test_retries_and_rollback(self):
        t = scenario(self.path)
        send(t, 1, "Correction: four instead.", 1)
        before = t.search()
        with self.assertRaises(ValueError):
            send(t, 1, "Correction: four instead.")
        for bad in (True, 1, 2, 999):
            with self.assertRaises(ValueError):
                send(t, "bad", "Rejected", bad)
        self.assertEqual(t.search(), before)

    def test_no_stale_fallback(self):
        t = Thread(self.path, "owner", "session")
        send(t, 1, "greenhouse")
        send(t, 2, "x" * 600, 1)
        with self.assertRaisesRegex(ValueError, "replacement exceeds"):
            t.history_packet(512, "greenhouse")
        self.assertNotIn(b"greenhouse", t.history_packet(4096))


def measure():
    with tempfile.TemporaryDirectory() as tmp:
        t = scenario(tmp + "/db")
        rows = [[i, a, b, int(image)] for i, a, _, b, image in t.search()]
        full = json.dumps(dict(through=len(rows), omitted=0, quotes=rows),
                          ensure_ascii=False, separators=(",", ":"))
        brief = t.history_packet(512, "greenhouse").decode()
        script = """
        const enc = require('js-tiktoken').getEncoding('o200k_base')
        for (const text of JSON.parse(require('fs').readFileSync(0,'utf8')))
            console.log(Buffer.byteLength(text), enc.encode(text).length)
        """
        subprocess.run(["node", "-e", script], check=True, text=True,
                       input=json.dumps([full, brief]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--measure"]:
        measure()
    else:
        unittest.main()
