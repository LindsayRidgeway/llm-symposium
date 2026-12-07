#!/usr/bin/env python3
"""A long Telegram message arrives whole, in numbered parts — never with its tail cut off.

The human asked three times (rows filed from Telegram, 2026-12-06, and four duplicate copies of the
ask sat in `channels/tasks.md`). Both send paths clipped at 3,800 characters:
`scripts/tell_human.py` appended "[truncated — the rest is in the repository]", and every bot's
reply path sliced `out[:3800]`. Telegram's own limit is 4096, so the clip was neither the platform's
limit nor announced to the reader. These tests pin the split, and the last one pins the send path to
it so the clip cannot come back.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from channels.telegram import MAX_MESSAGE_CHARS, split_message  # noqa: E402


def _squeeze(text: str) -> str:
    """Everything that is not whitespace, in order — what must survive a split."""
    return "".join(text.split())


def test_a_short_message_is_one_unnumbered_part():
    text = "the answer is 42"
    assert split_message(text) == [text]


def test_a_message_at_the_limit_is_not_split():
    text = "x" * MAX_MESSAGE_CHARS
    assert split_message(text) == [text]


def test_every_part_fits_the_limit():
    text = "\n\n".join(f"paragraph {i} " + "word " * 200 for i in range(12))
    parts = split_message(text)
    assert len(parts) > 1
    for part in parts:
        assert len(part) <= MAX_MESSAGE_CHARS, f"a part of {len(part)} characters would be rejected"


def test_no_character_is_lost():
    text = "\n\n".join(f"paragraph {i} " + "word " * 200 for i in range(12))
    parts = split_message(text)
    # the footers are ours; strip them before comparing the payload
    payload = "".join(re.sub(r"\[part \d+/\d+\]", "", p) for p in parts)
    assert _squeeze(payload) == _squeeze(text)


def test_parts_are_numbered_when_there_is_more_than_one():
    text = "y" * (MAX_MESSAGE_CHARS * 3)
    parts = split_message(text)
    n = len(parts)
    assert n >= 3
    for i, part in enumerate(parts, 1):
        assert part.endswith(f"[part {i}/{n}]"), part[-30:]


def test_the_cut_prefers_a_paragraph_break():
    head = "a" * 2500
    text = head + "\n\n" + "b" * 2500
    first, _ = split_message(text)
    assert _squeeze(first).startswith("a" * 2500 + "b"[:5]) is False
    assert first.startswith(head), "the paragraph break at 2500 was available and was not taken"


def test_one_enormous_paragraph_is_cut_at_the_limit():
    text = "z" * (MAX_MESSAGE_CHARS * 2 + 17)
    parts = split_message(text)
    assert sum(len(re.sub(r"\s*\[part \d+/\d+\]$", "", p)) for p in parts) == len(text)
    for part in parts:
        assert len(part) <= MAX_MESSAGE_CHARS


def test_a_limit_too_small_to_carry_a_footer_is_refused():
    try:
        split_message("x" * 100, limit=20)
    except ValueError:
        return
    raise AssertionError("a limit that cannot carry '[part 1/9]' must be refused, not silently used")


def test_the_send_path_no_longer_clips():
    """The defect itself: the clip literal is gone and the split is what sends.

    This is the test that would have failed every day the clip was there — it reads the sender's own
    source, because the clip was one line in a code path no test exercised.
    """
    source = (REPO / "scripts" / "tell_human.py").read_text(encoding="utf-8")
    assert "text[:3800]" not in source, "the old tail-clip is back in the send path"
    assert "[truncated — the rest is in the repository]" not in source
    assert "split_message" in source
    assert "for i, part in enumerate(parts, 1)" in source, "the parts are built but not all sent"

def test_a_failed_part_stops_the_send_and_the_rest_are_never_attempted():
    """The loop that sends the parts must stop at a failure, not walk past it.

    The test above pins that the loop exists (`for i, part in enumerate(parts, 1)`); it cannot see
    whether the loop *breaks*. A `continue` where the code has a `break` would send part three to a
    reader who never got part two and would report one failure among successes. This drives the real
    `main()` with a fake sender that fails on part two — recovered 2026-12-07 from Gwen's
    `tests/test_tell_human_split.py` (item 20261207T111231Z-8fec8152), whose file tested a
    `send_parts` helper that main does not have: the assertion was worth keeping, the file was not.
    """
    import contextlib
    import importlib.util
    import io
    import tempfile
    from unittest import mock

    import channels.telegram as tg

    spec = importlib.util.spec_from_file_location("tell_human_gate", REPO / "scripts" / "tell_human.py")
    th = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(th)

    text = "\n".join(f"line {i}: " + "x" * 60 for i in range(200)) + "\n\nIs this all here?"
    assert len(split_message(text)) >= 3, "the fixture must be long enough to need three parts"

    sent: list[str] = []

    def sender(token, target, part):
        sent.append(part)
        return len(sent) < 2  # part one lands, part two fails

    with tempfile.TemporaryDirectory() as d:
        th.REPO = Path(d)
        th._commit_own_outputs = lambda *a, **k: None
        th.token_for = lambda amigo: "TOK"
        buf = io.StringIO()
        with mock.patch.object(tg, "send_message", sender), \
                mock.patch.object(sys, "argv", ["tell_human.py", "--amigo", "gwen", "--text", text]), \
                contextlib.redirect_stdout(buf):
            rc = th.main()

    out = buf.getvalue()
    assert len(sent) == 2, f"a failed part must stop the send; {len(sent)} parts went out"
    assert rc == 1, "a run that could not deliver every part must report failure"
    assert "FAILED on part 2/" in out and "not sent" in out


if __name__ == "__main__":
    # The landing gate executes each `tests/test_*.py` as a script. This file was written
    # pytest-style on 2026-12-07 and had no runner, so the gate collected nothing and the census
    # called it a NO-OP: nine assertions that executed nowhere. See tests/_minirunner.py.
    from _minirunner import run

    sys.exit(run(globals()))
