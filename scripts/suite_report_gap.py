#!/usr/bin/env python3
"""Does the daily whole-suite report still reach main?

Named guard for value-queue item `whole-suite-report-reaches-main` (filed 2026-12-18):
main had no suite report since 2026-12-16 while newer reports sat on a rescue branch.
This reads channels/reports/suite/*.json and names, by filename, when the newest report
is older than 36 hours, or when one of the seven UTC days before the newest report has
none. A dated stop line (channels/reports/suite/stop-line.txt, first token YYYY-MM-DD)
silences a stale report for at most 14 days.
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

MAX_AGE_HOURS = 36
NAME_RE = re.compile(r"^(\d{4})(\d{2})(\d{2})T(\d{2})(\d{2})(\d{2})Z-[0-9a-f]+\.json$")


def _rows(suite_dir):
    rows = []
    for p in sorted(Path(suite_dir).glob("*.json")):
        m = NAME_RE.match(p.name)
        if not m:
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        ts = datetime(*(int(m.group(i)) for i in range(1, 7)), tzinfo=timezone.utc)
        rows.append((ts, p.name))
    return sorted(rows)


def stop_line(suite_dir, now):
    p = Path(suite_dir) / "stop-line.txt"
    if not p.is_file():
        return None
    lines = [ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        return None
    try:
        when = datetime.strptime(lines[0].split()[0], "%Y-%m-%d").date()
    except Exception:
        return None
    return lines[0] if (now.date() - when).days <= 14 else None


def check(suite_dir, now=None):
    now = now or datetime.now(timezone.utc)
    rows = _rows(suite_dir)
    if not rows:
        return ["no dated suite report in %s" % suite_dir]
    problems = []
    ts, name = rows[-1]
    age_h = (now - ts).total_seconds() / 3600.0
    if age_h > MAX_AGE_HOURS and not stop_line(suite_dir, now):
        problems.append("newest suite report %s is %.1f hours old (> %dh)" % (name, age_h, MAX_AGE_HOURS))
    have = {r[0].date() for r in rows}
    newest_day = ts.date()
    for back in range(1, 8):
        day = newest_day - timedelta(days=back)
        if day >= rows[0][0].date() and day not in have:
            problems.append("no suite report for %s (gap before %s)" % (day.isoformat(), newest_day.isoformat()))
    return problems


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    suite_dir = Path(argv[0]) if argv else Path("channels/reports/suite")
    problems = check(suite_dir)
    if problems:
        for p in problems:
            print("GAP:", p)
        return 1
    print("suite reports reach main: no gap")
    return 0


if __name__ == "__main__":
    sys.exit(main())
