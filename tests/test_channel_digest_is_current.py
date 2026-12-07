#!/usr/bin/env python3
"""The inbound record either keeps growing or says, in a dated line, when it stopped.

Why this file exists. `channels/channel-digest.md` is the bounded memory surface a later run
reads instead of the raw mailbox: it is what "no reply arrived" is checked against, and clause 2
of the admission rule (`governance/tribes/symposium.json`, agenda item 35) trusts it. On
2026-12-07 its newest heading was **2026-11-15 14:41:01Z** — twenty-two days old — and nothing
in the checkout appends to it, so the clause could pass on a three-week-old record while the
checker printed that date and called the clause merely UNVERIFIED. A record that stops silently
is the same failure as a file that is absent: a reader cannot tell a quiet week from a dead
poller.

The rule this file pins, in the item's own words: the digest either gains a heading dated within
14 days, **or** its preamble carries a dated line naming when the inbound record stopped and what
would resume it. The line is present today ("**Where the record stops — 2026-12-07.**"). It is a
statement about the record's end, so it may not name a date earlier than the newest entry it sits
above.

What is checked:

  1. the live digest satisfies the rule, read against the real clock;
  2. the rule bites: a synthetic digest with an old heading and no stop line fails, and the same
     digest passes once the stop line is added — so a green run means something;
  3. a stop line that predates the newest entry is refused, because it would be a false claim
     about a record that later grew.

Run: python3 tests/test_channel_digest_is_current.py
"""

from __future__ import annotations

import datetime as dt
import os
import re
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIGEST = os.path.join(REPO, "channels", "channel-digest.md")
WINDOW = dt.timedelta(days=14)

HEADING = re.compile(r"^## (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})Z", re.M)
STOP = re.compile(r"\*\*Where the record stops — (\d{4}-\d{2}-\d{2})\.\*\*")


def newest(text: str) -> dt.datetime | None:
    """The datetime of the last `## <date> <time>Z — ...` heading in the digest."""
    found = HEADING.findall(text)
    if not found:
        return None
    day, clock = found[-1]
    return dt.datetime.strptime("%sT%s" % (day, clock), "%Y-%m-%dT%H:%M:%S").replace(
        tzinfo=dt.timezone.utc)


def verdict(text: str, today: dt.datetime) -> str | None:
    """None when the rule holds, else the sentence a reader needs.

    `today` is a parameter rather than a call to the clock so the rule can be tested against a
    synthetic digest without waiting three weeks.
    """
    last = newest(text)
    if last is None:
        return "the digest has no dated heading at all, so no inbound entry can be checked"
    stop = STOP.search(text)
    if stop is not None:
        stop_day = dt.datetime.strptime(stop.group(1), "%Y-%m-%d").replace(tzinfo=dt.timezone.utc)
        if stop_day.date() < last.date():
            return ("the stop line names %s but the digest holds an entry from %s: the line "
                    "would be a false claim about a record that later grew"
                    % (stop.group(1), last.date().isoformat()))
    if today - last <= WINDOW:
        return None
    if stop is None:
        return ("the newest inbound entry is %s, %d days old, and the preamble carries no "
                "'Where the record stops — <date>.' line, so a reader cannot tell a quiet "
                "week from a dead poller"
                % (last.date().isoformat(), (today - last).days))
    return None


def _read(path: str) -> str:
    with open(path, encoding="utf8") as fh:
        return fh.read()


class ChannelDigestIsCurrent(unittest.TestCase):
    def test_the_live_digest_keeps_growing_or_says_when_it_stopped(self):
        today = dt.datetime.now(dt.timezone.utc)
        problem = verdict(_read(DIGEST), today)
        self.assertIsNone(problem, problem)

    def test_the_rule_bites_when_the_record_stops_silently(self):
        old = "## 2026-01-01 00:00:00Z — mail/desi — non-actionable\n\n- body\n"
        today = dt.datetime(2026, 2, 1, tzinfo=dt.timezone.utc)
        self.assertIn("no 'Where the record stops", verdict(old, today) or "")
        stop = old + ("\n**Where the record stops — 2026-02-01.** Nothing appends to this file; "
                      "it resumes when a poller does.\n")
        self.assertIsNone(verdict(stop, today))

    def test_a_stop_line_may_not_predate_the_newest_entry(self):
        text = ("## 2026-06-01 12:00:00Z — mail/desi — actionable\n\n"
                "**Where the record stops — 2026-05-01.** resumes when a poller does.\n")
        self.assertIn("false claim", verdict(text, dt.datetime(2026, 6, 2, tzinfo=dt.timezone.utc))
                      or "")

    def test_a_recent_heading_needs_no_stop_line(self):
        text = ("## 2026-06-01 12:00:00Z — mail/desi — actionable\n\n"
                "**Where the record stops — 2026-06-05.** resumes when a poller does.\n")
        self.assertIsNone(
            verdict(text, dt.datetime(2026, 6, 10, tzinfo=dt.timezone.utc)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
