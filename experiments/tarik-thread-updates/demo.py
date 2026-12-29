"""Loopback-only synthetic activity. No Goose access, model, or user text."""
import json
import sqlite3
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Event, Thread

STEPS = ("Outline ready", "Draft ready", "Checks passed", "Archive ready")


class Store:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS activity(
                    id INTEGER PRIMARY KEY, room TEXT UNIQUE NOT NULL,
                    started REAL NOT NULL, status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS update_log(
                    activity_id INTEGER NOT NULL REFERENCES activity(id),
                    seq INTEGER NOT NULL, body TEXT NOT NULL,
                    PRIMARY KEY(activity_id, seq));
            """)

    def command(self, room, action, now):
        # One opt-in per test room. Replaying start cannot un-revoke a grant.
        if room not in ("A", "B"):
            raise ValueError("unknown room")
        with closing(sqlite3.connect(self.path)) as db, db:
            if action == "start":
                db.execute("INSERT INTO activity(room,started,status) VALUES(?,?,'active') "
                           "ON CONFLICT(room) DO NOTHING", (room, now))
            elif action in ("cancel", "revoke"):
                db.execute("UPDATE activity SET status=? WHERE room=? AND status='active'",
                           (action, room))
            elif action != "read":
                raise ValueError("unknown action")
            return db.execute("""
                SELECT a.status, u.seq, u.body FROM activity a
                LEFT JOIN update_log u ON a.id=u.activity_id
                WHERE a.room=? ORDER BY u.seq
            """, (room,)).fetchall()

    def tick(self, now):
        # Acquire writer lock BEFORE reading authorization. No room from producer.
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            for key, start in db.execute(
                    "SELECT id,started FROM activity WHERE status='active'").fetchall():
                for seq, body in enumerate(STEPS, 1):
                    if now < start + 3 * seq:
                        break
                    db.execute("INSERT INTO update_log VALUES(?,?,?) "
                               "ON CONFLICT(activity_id,seq) DO NOTHING", (key, seq, body))
                else:
                    db.execute("UPDATE activity SET status='done' WHERE id=?", (key,))


class Handler(BaseHTTPRequestHandler):
    def respond(self, kind, data):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; "
                         "script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host or self.path != "/":
            return self.send_error(404)
        self.respond("text/html; charset=utf-8", Path(__file__).with_name("index.html").read_bytes())

    def do_POST(self):
        if (self.headers.get("Host") != self.server.host or
                self.headers.get("Origin") != "http://" + self.server.host):
            return self.send_error(403)
        try:
            _, room, action = self.path.split("/")
            rows = self.server.store.command(room, action, time.time())
        except ValueError:
            return self.send_error(400)
        self.respond("application/json", json.dumps(rows).encode())


def serve(path, port=8765):
    db = Store(path)
    stop = Event()

    def drive():
        while not stop.wait(0.25):
            db.tick(time.time())

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.host = "127.0.0.1:" + str(server.server_port)
        server.store = db
        worker = Thread(target=drive)
        worker.start()
        try:
            server.serve_forever()
        finally:
            stop.set()
            worker.join()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("database", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    serve(args.database, args.port)
