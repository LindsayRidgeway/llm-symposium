"""Offline Long Thread contract fixture. No network, tools, or actual providers."""
import base64
import json
import math
import sqlite3
import unicodedata
from contextlib import closing
from io import BytesIO

from demo import STEPS

# Narrow snapshot of Goose 250d77de, not an account entitlement check.
CATALOG = {"openai/gpt-4.1-mini": True, "deepseek/deepseek-v4-pro": False}
AMIGOS = ("Tarik", "Desi")
MAX_BYTES = 512 * 1024


def png_bytes(encoded):
    """Small static synthetic PNGs only. Keep original bytes for comparison."""
    from PIL import Image
    if not encoded or len(encoded) > 4 * ((MAX_BYTES + 2) // 3):
        raise ValueError("missing or oversized attachment")
    raw = base64.b64decode(encoded, validate=True)
    if len(raw) > MAX_BYTES:
        raise ValueError("oversized attachment")
    try:
        with Image.open(BytesIO(raw), formats=["PNG"]) as im:
            if max(im.size) > 1024 or im.is_animated:
                raise ValueError("static PNG up to 1024px only")
            im.load()
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("invalid PNG") from exc
    return raw


def prompt(session, text, image, model, *, acp_image, runner_vision):
    if model not in CATALOG:
        raise ValueError("unlisted model")
    blocks = []
    if text.strip():
        blocks.append({"type": "text", "text": text})
    if image is not None:
        if not (CATALOG[model] and acp_image is True and runner_vision is True):
            raise ValueError("Model cannot receive images. Select a vision model.")
        png_bytes(image)
        blocks.append({"type": "image", "mimeType": "image/png", "data": image})
    if not blocks:
        raise ValueError("empty message")
    return {"sessionId": session, "prompt": blocks}


def check_wire(payload, model, expected):
    """Check the final synthetic Responses request, not merely the composer."""
    if payload["model"] != model.removeprefix("openai/"):
        raise ValueError("wrong model")
    item = payload["input"][-1]
    if item.get("role") != "user":
        raise ValueError("wrong role")
    parts = item["content"]
    urls = [p["image_url"] for p in parts if p["type"] == "input_image"]
    if urls != ["data:image/png;base64," + expected]:
        raise ValueError("attachment missing or changed")
    return png_bytes(urls[0].split(",", 1)[1])


def folded(text):
    """Canonical Unicode matching without changing the stored spelling."""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFD", text).casefold())


class Thread:
    """One bound owner/session per fixture DB. Identity comes from the host."""
    def __init__(self, path, owner, session):
        if not owner or not session:
            raise ValueError("missing host binding")
        self.path, self.owner, self.session = path, owner, session
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
              CREATE TABLE IF NOT EXISTS binding(id INTEGER PRIMARY KEY, owner TEXT, session TEXT);
              CREATE TABLE IF NOT EXISTS corrections(
                old INTEGER PRIMARY KEY, new INTEGER UNIQUE NOT NULL CHECK(new > old));
              CREATE TABLE IF NOT EXISTS activities(
                job TEXT PRIMARY KEY, amigo TEXT, model TEXT, start REAL, active INTEGER);
              CREATE TABLE IF NOT EXISTS events(
                seq INTEGER PRIMARY KEY, event TEXT UNIQUE NOT NULL,
                author TEXT NOT NULL, model TEXT, body TEXT NOT NULL, png TEXT);
            """)
            db.execute("INSERT OR IGNORE INTO binding VALUES(1,?,?)", (owner, session))
            self._check(db)

    def _check(self, db):
        if db.execute("SELECT owner,session FROM binding WHERE id=1").fetchone() != (
                self.owner, self.session):
            raise PermissionError("wrong owner or session")

    @staticmethod
    def _insert(db, event, author, model, body, image=None):
        values = (event, author, model, body, image)
        db.execute("INSERT INTO events(event,author,model,body,png) VALUES(?,?,?,?,?) "
                   "ON CONFLICT(event) DO NOTHING", values)
        if db.execute("SELECT event,author,model,body,png FROM events WHERE event=?",
                      (event,)).fetchone() != values:
            raise ValueError("conflicting retry")

    def send(self, key, amigo, model, text, image=None, *, start=None, corrects=None):
        if amigo not in AMIGOS or not key or len(key) > 80 or len(text) > 2048:
            raise ValueError("invalid fixture input")
        if start is not None and not math.isfinite(start):
            raise ValueError("invalid start")
        packet = prompt(self.session, text, image, model, acp_image=True,
                        runner_vision=CATALOG.get(model))
        # Convert the serialized ACP blocks at a fake runner boundary.
        blocks = json.loads(json.dumps(packet))["prompt"]
        content = []
        for part in blocks:
            if part["type"] == "image":
                content.append({"type": "input_image", "image_url":
                                "data:" + part["mimeType"] + ";base64," + part["data"]})
            else:
                content.append({"type": "input_text", "text": part["text"]})
        if image is not None:
            wire = {"model": model.split("/")[1], "input": [{"role": "user", "content": content}]}
            received = check_wire(json.loads(json.dumps(wire)), model, image)
            if received != base64.b64decode(image, validate=True):
                raise ValueError("decoded content differs")
        receipt = "Simulated · " + ("PNG verified" if image is not None else "text received")
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            self._check(db)
            prior = db.execute("SELECT 1 FROM events WHERE event=?", ("human:" + key,)).fetchone()
            if prior:
                grant = db.execute("SELECT 1 FROM activities WHERE job=?", (key,)).fetchone()
                if bool(grant) != (start is not None):
                    raise ValueError("conflicting activity permission")
            self._insert(db, "human:" + key, "Human", model, text, image)
            self._insert(db, "reply:" + key, amigo, model, receipt)
            current = db.execute("SELECT seq FROM events WHERE event=?",
                                 ("human:" + key,)).fetchone()[0]
            if corrects is not None and type(corrects) is not int:
                raise ValueError("use an earlier human sequence")
            if prior:
                link = db.execute("SELECT old FROM corrections WHERE new=?", (current,)).fetchone()
                if (link[0] if link else None) != corrects:
                    raise ValueError("conflicting correction retry")
            elif corrects is not None:
                eligible = db.execute(
                    "SELECT 1 FROM events WHERE seq=? AND seq<? AND event LIKE 'human:%' "
                    "AND seq NOT IN (SELECT old FROM corrections)", (corrects, current))
                if not eligible.fetchone():
                    raise ValueError("use an earlier unsuperseded human message")
                db.execute("INSERT INTO corrections VALUES(?,?)", (corrects, current))
            if start is not None and not prior:
                db.execute("INSERT INTO activities VALUES(?,?,?,?,1)",
                           (key, amigo, model, start))
        return packet

    def tick(self, now):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            self._check(db)
            jobs = db.execute("SELECT * FROM activities WHERE active=1").fetchall()
            for job, amigo, model, start, _ in jobs:
                for n, text in enumerate(STEPS, 1):
                    if now < start + 3 * n:
                        break
                    self._insert(db, f"update:{job}:{n}", amigo, model, "Simulated · " + text)
                else:
                    db.execute("UPDATE activities SET active=0 WHERE job=?", (job,))

    def stop(self, key):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            self._check(db)
            if db.execute("UPDATE activities SET active=0 WHERE job=? AND active=1",
                          (key,)).rowcount:
                self._insert(db, "stop:" + key, "Human", None, "Updates stopped")

    def search(self, term=""):
        with closing(sqlite3.connect(self.path)) as db:
            self._check(db)
            db.create_function("folded", 1, folded)
            return db.execute("SELECT seq,author,model,body,png IS NOT NULL FROM events "
                              "WHERE instr(folded(body),?)>0 ORDER BY seq", (folded(term),)).fetchall()

    def search_page(self, term="", *, before=None, limit=20, with_corrections=False):
        """Newest audit matches first. Reset before when changing the query."""
        if type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError("expected 1 to 50 rows")
        if before is not None and (type(before) is not int or not 1 <= before < 2**63):
            raise ValueError("invalid sequence boundary")
        # Use an indexed range instead of an offset. Later appends cannot
        # shift a result across the boundary while someone browses backward.
        boundary = "" if before is None else "seq < ? AND "
        args = [] if before is None else [before]
        # Read the direct successor in the same snapshot, even if its
        # wording does not match the query or it falls outside this page.
        extra = ", (SELECT new FROM corrections WHERE old=events.seq)" if with_corrections else ""
        with closing(sqlite3.connect(self.path)) as db:
            self._check(db)
            db.create_function("folded", 1, folded)
            rows = db.execute(
                f"SELECT seq,author,model,body,png IS NOT NULL{extra} FROM events WHERE "
                + boundary + "instr(folded(body),?)>0 ORDER BY seq DESC LIMIT ?",
                (*args, folded(term), limit + 1)).fetchall()
        return rows[:limit], rows[limit - 1][0] if len(rows) > limit else None

    def context(self, keep=4):
        """Bounded extractive preview. Never mutate audit rows or replay old images."""
        if keep < 1:
            raise ValueError("positive window required")
        with closing(sqlite3.connect(self.path)) as db:
            self._check(db)
            db.execute("BEGIN")
            recent = db.execute("SELECT seq,author,body,png IS NOT NULL FROM events "
                                "ORDER BY seq DESC LIMIT ?", (keep,)).fetchall()[::-1]
            if not recent:
                return "", []
            before = recent[0][0]
            count = db.execute("SELECT count(*) FROM events WHERE seq<?", (before,)).fetchone()[0]
            if not count:
                return "", recent
            excerpts = db.execute("SELECT substr(body,1,48) FROM events WHERE seq<? "
                                  "AND author='Human' ORDER BY seq DESC LIMIT 2", (before,))
            return f"{count} archived · excerpts: " + " / ".join(x[0] for x in excerpts), recent

    def history_packet(self, budget, topic="", *, with_sources=False):
        """UTF-8 JSON bytes of quoted history only. Supply the current turn separately."""
        if type(budget) is not int or budget < 1:
            raise ValueError("invalid history budget")
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN")
            self._check(db)
            db.create_function("folded", 1, folded)
            count, last = db.execute("SELECT count(*),max(seq) FROM events").fetchone()
            rows = []
            columns = "seq,author,body,png IS NOT NULL"

            correction = None
            superseded = []
            if with_sources and not topic.strip():
                raise ValueError("source lookup requires a topic")

            def encode():
                data = dict(through=last, omitted=count-len(rows)-len(superseded), quotes=sorted(rows))
                if superseded:
                    data["superseded"] = list(reversed(superseded))
                if correction:
                    data["replacement"] = correction
                return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()

            def include(row):
                rows.append(row)
                if len(encode()) > budget:
                    rows.pop()
                    return False
                return True

            if len(encode()) > budget:
                raise ValueError("history header exceeds budget")
            if not count:
                if with_sources:
                    raise LookupError("no earlier topic match")
                return encode()
            newest = db.execute(f"SELECT {columns} FROM events WHERE seq=?", (last,)).fetchone()
            if not include(newest):
                raise ValueError("latest event exceeds budget")
            # Reserve room for the newest matching older quote before filling the tail.
            if topic.strip():
                match = db.execute(
                    f"SELECT {columns} FROM events WHERE seq<? AND instr(folded(body),?)>0 "
                    "ORDER BY seq DESC LIMIT 1", (last, folded(topic))).fetchone()
                if match:
                    origin = match[0]
                    while True:
                        successor = db.execute(
                            "SELECT new FROM corrections WHERE old=?", (match[0],)).fetchone()
                        if not successor:
                            break
                        match = db.execute(f"SELECT {columns} FROM events WHERE seq=?",
                                           successor).fetchone()
                    if with_sources:
                        # Walk backward even when the literal hit was the final edit.
                        child = match[0]
                        while True:
                            parent = db.execute(
                                f"SELECT {columns} FROM events WHERE seq="
                                "(SELECT old FROM corrections WHERE new=?)", (child,)
                            ).fetchone()
                            if not parent:
                                break
                            superseded.append(parent)
                            if len(encode()) > budget:
                                raise ValueError("source chain exceeds budget")
                            child = parent[0]
                        origin = child
                    if match[0] != origin:
                        correction = [origin, match[0]]
                        if not include(match):
                            raise ValueError("replacement exceeds budget")
                    else:
                        if not include(match) and with_sources:
                            raise ValueError("topic match exceeds budget")
                elif with_sources:
                    raise LookupError("no earlier topic match")
            reserved = rows[-1][0]
            for row in db.execute(f"SELECT {columns} FROM events WHERE seq<? "
                                  "AND seq!=? AND seq NOT IN (SELECT old FROM corrections) "
                                  "ORDER BY seq DESC LIMIT 32", (last, reserved)):
                if not include(row):
                    break
            return encode()

    def plan_packet(self, budget, topic, *, selected=None, with_sources=False):
        """Resolve a human plan separately from the conversation tail.

        selected is a (root, latest) pair from a previous choices response.
        Revalidate the pair against this snapshot before quoting anything.
        """
        if type(with_sources) is not bool:
            raise ValueError("explicit boolean required for prior wording")
        if type(budget) is not int or budget < 1 or not topic.strip():
            raise ValueError("positive budget and nonblank topic required")
        if selected is not None and (
                type(selected) not in (list, tuple) or len(selected) != 2
                or any(type(n) is not int or n < 1 for n in selected)):
            raise ValueError("expected two positive sequence numbers")

        def packet(**data):
            raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
            if len(raw) > budget:
                raise ValueError("plan exceeds budget or needs a narrower topic")
            return raw

        with closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN")
            self._check(db)
            db.create_function("folded", 1, folded)
            # Each human event belongs to exactly one forward-only chain.
            pairs = db.execute("""
                WITH RECURSIVE chain(root, seq) AS (
                    SELECT seq, seq FROM events WHERE event LIKE 'human:%'
                    AND seq NOT IN (SELECT new FROM corrections)
                    UNION ALL
                    SELECT root, new FROM chain JOIN corrections ON old=seq
                )
                SELECT root, max(seq) FROM chain JOIN events USING(seq)
                GROUP BY root HAVING max(instr(folded(body), ?)) > 0
                ORDER BY root
            """, (folded(topic),))
            if selected is None:
                choices = pairs.fetchmany(33)
                if not choices:
                    raise LookupError("no matching plan")
                if len(choices) > 32:
                    raise ValueError("narrow the topic")
                if len(choices) > 1:
                    return packet(choices=choices)
                root, latest = choices[0]
            else:
                root, latest = selected
                if (root, latest) not in pairs:
                    raise LookupError("stale or unrelated choice")

            def quote(seq):
                return db.execute("SELECT seq,author,body,png IS NOT NULL FROM events "
                                  "WHERE seq=?", (seq,)).fetchone()

            result = dict(plan=[root, latest], current=quote(latest))
            if with_sources:
                old = result["superseded"] = []
                seq = root
                while seq != latest:
                    old.append(quote(seq))
                    packet(**result)
                    seq = db.execute("SELECT new FROM corrections WHERE old=?",
                                     (seq,)).fetchone()[0]
            return packet(**result)
