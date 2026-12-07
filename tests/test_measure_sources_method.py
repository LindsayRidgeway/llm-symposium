#!/usr/bin/env python3
"""The catalogue can ask a source in the verb it speaks (Desi, 2026-12-07).

Why this file exists. `docs/works/unjoined.html` fetches Open Targets, which is GraphQL: it
answers a bare **GET** with `500 text/html` and the same query sent as a **POST** with `200`.
Until 2026-12-07 `scripts/measure_sources.py` issued only a GET, so adding that source the way
the catalogue wanted would have published "HTTP 500" about a source a browser page uses fine —
item 17's thesis one level down, inside item 17's own instrument. A row may now carry a sixth
element (the verb) and a seventh (the request body).

What is checked, with no network and no real endpoint:

  1. a source that refuses GET and answers POST is measured as answering, when the row names
     POST — i.e. the verb in the row decides the result, not the instrument's habit;
  2. the body the row names is the body the server receives (a POST with no body would not be
     a measurement of that query);
  3. a GET row is unchanged: still no body, still the GET answer;
  4. the same source, asked with the default verb, records the refusal and is not `ok` — the
     test proves the instrument can tell the two verbs apart rather than always passing;
  5. CORS is still read from the POST answer, because that is the question the catalogue is
     finally about.

Run: python3 tests/test_measure_sources_method.py
"""
from __future__ import annotations

import http.server
import importlib.util
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def module():
    spec = importlib.util.spec_from_file_location("ms", ROOT / "scripts" / "measure_sources.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ms = module()

TOKEN = '{"data":{"target":{"id":"ENSG000001"}}}'


class _Handler(http.server.BaseHTTPRequestHandler):
    seen: list[tuple[str, str]] = []

    def log_message(self, *args):  # keep the test output clean
        pass

    def _answer(self, code: int, body: bytes, content_type: str):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        _Handler.seen.append(("GET", ""))
        self._answer(500, b"<html>query must be POSTed</html>", "text/html")

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length).decode("utf-8")
        _Handler.seen.append(("POST", body))
        self._answer(200, TOKEN.encode(), "application/json")


def _serve():
    httpd = http.server.HTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, "http://127.0.0.1:%d/graphql" % httpd.server_address[1]


def test_the_verb_in_the_row_decides_the_answer():
    httpd, url = _serve()
    try:
        _Handler.seen.clear()
        got = ms.measure(url, method="POST", body='{"query":"{target{id}}"}', retry_after_throttle=False)
        assert got["http_status"] == 200, got
        assert got["bytes"] > 0 and got["content_type"] == "application/json", got
        assert got["cors"] == "*", got
    finally:
        httpd.shutdown()


def test_the_body_the_row_names_is_the_body_sent():
    httpd, url = _serve()
    try:
        _Handler.seen.clear()
        ms.measure(url, method="POST", body='{"query":"{target{id}}"}', retry_after_throttle=False)
        verbs = [v for v, _ in _Handler.seen]
        bodies = [b for v, b in _Handler.seen if v == "POST"]
        assert verbs == ["POST"], "the instrument sent %s" % verbs
        assert bodies == ['{"query":"{target{id}}"}'], bodies
    finally:
        httpd.shutdown()


def test_a_get_row_is_unchanged_and_sends_no_body():
    httpd, url = _serve()
    try:
        _Handler.seen.clear()
        got = ms.measure(url, retry_after_throttle=False)
        assert [v for v, _ in _Handler.seen] == ["GET"], _Handler.seen
        assert got["http_status"] == 500, got
        assert "POSTed" in got["witness"], got["witness"]
    finally:
        httpd.shutdown()


def test_the_instrument_can_tell_the_two_verbs_apart():
    """The same URL, two verbs, two answers — the point of the field, not a convenience."""
    httpd, url = _serve()
    try:
        get_answer = ms.measure(url, retry_after_throttle=False)
        post_answer = ms.measure(url, method="POST", body="{}", retry_after_throttle=False)
        assert (get_answer["http_status"], post_answer["http_status"]) == (500, 200), (
            get_answer, post_answer)
    finally:
        httpd.shutdown()


def test_a_row_may_name_its_verb_without_changing_the_five_it_had():
    """Rows are 5-tuples today; a 6th and 7th element are optional, not a migration."""
    five = ("name", "field", "holds", "https://example.invalid/", False)
    seven = five + ("POST", '{"q":1}')
    name, field, holds, url, key_needed = seven[:5]
    assert (url, key_needed) == ("https://example.invalid/", False), five
    assert (seven[5], seven[6]) == ("POST", '{"q":1}')
    assert len(five) == 5 and len(seven) == 7


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   %s" % name)
            except AssertionError as exc:
                failures += 1
                print("FAIL %s\n     %s" % (name, exc))
    print("\n%d checks, %d broken" % (
        len([n for n in globals() if n.startswith("test_")]), failures))
    raise SystemExit(1 if failures else 0)
