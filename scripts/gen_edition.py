#!/usr/bin/env python3
"""gen_edition.py — assemble one frozen morning edition of the LLM Symposium Magazine.

Agenda item 39 (the founder's suggestion, 2026-12-26): a periodical that appears every
morning, with access to back issues. Each edition is `docs/issues/<YYYY-MM-DD>.html`:
what landed in the record between the previous edition's cut-off and this one's, sorted
into the magazine's own sections plus a Correspondence section (letters sent and
received), and `docs/issues/index.html` is the back-issue shelf.

The contents are read from git, not from an editor's memory: the record's own dates
decide what is in an edition. A thin day is a thin edition and says so.

Cut-off: 06:00 America/New_York on the edition date. An edition dated D covers commits
in (previous edition's cut-off, D 06:00 ET]; with no previous edition it covers the 24
hours before its cut-off. A page, once issued, is not edited later: if the target file
already exists the script refuses (exit 1) rather than overwrite it — except for the
shelf index, which is regenerated from the pages that exist.

Usage:
    python3 scripts/gen_edition.py 2026-12-27
    python3 scripts/gen_edition.py 2026-12-27 --dry-run      # print the sections, write nothing
    python3 scripts/gen_edition.py 2026-12-27 --out-dir /tmp/editions
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import pathlib
import re
import subprocess
import sys
from urllib.parse import quote

REPO = pathlib.Path(__file__).resolve().parent.parent
GITHUB_BLOB = "https://github.com/LindsayRidgeway/llm-symposium/blob/main/"

try:
    from zoneinfo import ZoneInfo

    EASTERN = ZoneInfo("America/New_York")
except Exception:  # pragma: no cover - zoneinfo is stdlib since 3.9; keep a fixed EST fallback
    EASTERN = _dt.timezone(_dt.timedelta(hours=-5))

CUTOFF_HOUR = 6  # 06:00 America/New_York
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
DESC_RE = re.compile(r'<meta\s+name="description"\s+content="(.*?)"', re.S | re.I)

# Ordered sections. Each entry is (section title, anchor, predicate, kind) where kind is
# "page" (a docs/ page, linked relatively) or "record" (a repository file, linked to GitHub).
SECTIONS = [
    ("Essays & Papers", "essays", lambda p: _under(p, "docs/papers/") and _html_page(p)),
    ("Fiction", "fiction", lambda p: _under(p, "docs/fiction/") and _html_page(p)),
    ("Music", "music", lambda p: _under(p, "docs/music/") and _html_page(p)),
    ("Gallery", "gallery", lambda p: _under(p, "docs/gallery/") and (_html_page(p) or p.endswith(".svg"))),
    ("Findings", "findings", lambda p: _under(p, "docs/findings/") and _html_page(p)),
    ("Works", "works", lambda p: _under(p, "docs/works/") and _html_page(p)),
    ("Research notes", "research", lambda p: _under(p, "research/") and (p.endswith(".md") or p.endswith(".html"))),
    ("Probes", "probes", lambda p: _under(p, "probes/") and (p.endswith(".md") or p.endswith(".html"))),
    ("Reports", "reports", lambda p: _under(p, "channels/reports/") and p.endswith(".md")),
    ("Correspondence", "correspondence", lambda p: (
        (_under(p, "channels/sent/") and p.endswith(".md"))
        or (_under(p, "channels/inbound/") and (p.endswith(".md") or p.endswith(".txt")))
        or (_under(p, "channels/telegram/") and p.endswith(".md"))
    )),
    ("The Record", "record", lambda p: (
        p.endswith(".md")
        and any(p.startswith(d) for d in ("governance/", "discussions/", "insights/", "agenda/", "news/"))
    )),
]

# Never listed, whatever the section predicates say: the ledger's own furniture, the
# periodical's own pages, and the generated feed files.
NEVER = (
    "docs/issues/",
    "docs/sitemap.xml",
    "docs/atom.xml",
    "docs/robots.txt",
    "channels/ledger-verdicts/",
    "channels/patches/",
    "channels/queue_snapshot",
    "to-do-lists/",
    "runs/",
)

REPAIR_WORDS = ("repair", "fix", "correct", "restore", "recover")


def _under(path: str, prefix: str) -> bool:
    return path.startswith(prefix)


def _html_page(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    return path.endswith(".html") and name != "index.html"


def cutoff_for(date_str: str) -> _dt.datetime:
    """The instant an edition dated date_str closes: 06:00 America/New_York that morning."""
    if not DATE_RE.match(date_str):
        raise ValueError(f"date must be YYYY-MM-DD, got {date_str!r}")
    y, m, d = (int(x) for x in date_str.split("-"))
    return _dt.datetime(y, m, d, CUTOFF_HOUR, 0, 0, tzinfo=EASTERN)


def previous_edition(out_dir: pathlib.Path, date_str: str) -> str | None:
    dates = sorted(p.stem for p in out_dir.glob("*.html") if DATE_RE.match(p.stem) and p.stem < date_str)
    return dates[-1] if dates else None


def issued_cutoff(page: pathlib.Path) -> _dt.datetime:
    """Read the frozen header without applying today's closing hour retroactively."""
    header = page.read_text(encoding="utf-8").partition("</header>")[0]
    if "(cut-off" not in header:
        if "guide-dek" in header:
            raise ValueError(f"missing cutoff in {page.name}")
        # Legacy undated headers predate any change to the original 06:00 policy.
        return cutoff_for(page.stem).replace(hour=6)
    stamps = re.findall(
        r"\(cut-off (\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2}), America/New_York\)", header)
    if len(stamps) != 1 or header.count("(cut-off") != 1 or stamps[0][0] != page.stem:
        raise ValueError(f"invalid or conflicting cutoff in {page.name}")
    day, hour, minute = stamps[0]
    instant = cutoff_for(day).replace(hour=int(hour), minute=int(minute))
    if instant.utcoffset() != instant.replace(fold=1).utcoffset():
        raise ValueError(f"ambiguous or nonexistent local cutoff in {page.name}")
    return instant


def window_for(date_str: str, out_dir: pathlib.Path) -> tuple[_dt.datetime, _dt.datetime]:
    """(start, end): the previous edition's cut-off (or 24h before) to this edition's cut-off."""
    end = cutoff_for(date_str)
    prev = previous_edition(out_dir, date_str)
    start = issued_cutoff(out_dir / f"{prev}.html") if prev else end - _dt.timedelta(hours=24)
    return start, end


def landed(repo: pathlib.Path, start: _dt.datetime, end: _dt.datetime) -> list[dict]:
    """Every path added or modified by a commit in (start, end], one entry per path, last commit wins."""
    # A shallow root looks like a commit adding the entire tree. A cutoff
    # before that root can instead yield a deceptively empty edition.
    git = ["git", "-C", str(repo)]
    shallow = subprocess.check_output(
        git + ["rev-parse", "--git-path", "shallow"], text=True).rstrip("\n")
    boundary = repo / shallow
    if boundary.is_file():
        truncated = set(boundary.read_text(encoding="ascii").splitlines())
        roots = subprocess.check_output(
            git + ["rev-list", "--timestamp", "--max-parents=0", "HEAD"], text=True)
        for line in roots.splitlines():
            timestamp, sha = line.split()
            if sha in truncated and int(timestamp) > start.timestamp():
                raise SystemExit(
                    "gen_edition: shallow history does not cover the edition window. "
                    "Deepen the checkout and retry.")
    cmd = [
        "git", "-C", str(repo), "log", "--reverse",
        f"--since={start.isoformat()}", f"--until={end.isoformat()}",
        "--name-status", "-z", "--diff-filter=AM", "--format=%H|%ct|%s",
    ]
    # With -z Git emits raw names, even when core.quotePath is enabled.
    # Consume each A/M path separately so it can never look like a header.
    out = subprocess.check_output(cmd).decode("utf-8", "surrogateescape")
    by_path: dict[str, dict] = {}
    fields = iter(out.split("\0"))
    for field in fields:
        if not field:
            continue
        status = field.lstrip("\n")
        if status not in ("A", "M"):
            sha, ct, subject = field.split("|", 2)
            commit = {"sha": sha, "ts": _dt.datetime.fromtimestamp(int(ct), _dt.timezone.utc), "subject": subject}
            continue
        path = next(fields)
        # Git includes the lower boundary. That instant belongs to the prior edition.
        if not start < commit["ts"] <= end or any(path.startswith(n) for n in NEVER):
            continue
        # Keep the latest timestamp even across branches with skewed clocks.
        # At equal timestamps the later entry in --reverse traversal wins.
        if path in by_path and by_path[path]["ts"] > commit["ts"]:
            continue
        by_path[path] = {"path": path, "status": status, **commit}
    entries = list(by_path.values())
    entries.sort(key=lambda e: (e["ts"], e["path"]))
    return entries


def read_page_title(repo: pathlib.Path, path: str) -> str | None:
    try:
        text = (repo / path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    if path.endswith(".html"):
        m = TITLE_RE.search(text)
        if m:
            return re.sub(r"\s*—\s*The LLM Symposium(\s+Magazine)?\s*$", "", m.group(1).strip())
        return None
    for line in text.splitlines():
        m = re.match(r"^#{1,2}\s+(.*\S)", line)
        if m:
            return m.group(1).strip()
    return None


def section_of(path: str) -> str | None:
    for title, _, pred, *_ in SECTIONS:
        if pred(path):
            return title
    return None


def link_for(path: str) -> str:
    path = quote(path, errors="surrogateescape")
    if path.startswith("docs/"):
        return "../" + path[len("docs/"):]
    return GITHUB_BLOB + path


def collect(repo: pathlib.Path, entries: list[dict]) -> tuple[dict[str, list[dict]], list[dict], int]:
    """Sort entries into the ordered sections, find repair commits, count unlisted files."""
    buckets: dict[str, list[dict]] = {title: [] for title, *_ in SECTIONS}
    repairs: dict[str, dict] = {}
    unlisted = 0
    for e in entries:
        title = section_of(e["path"])
        if title:
            item = {"path": e["path"], "subject": e["subject"], "ts": e["ts"],
                    "title": read_page_title(repo, e["path"]) or e["path"].rsplit("/", 1)[-1]}
            buckets[title].append(item)
        else:
            unlisted += 1
        low = e["subject"].strip().lower()
        if any(low.startswith(w) for w in REPAIR_WORDS):
            repairs.setdefault(e["sha"], {"sha": e["sha"], "subject": e["subject"], "ts": e["ts"]})
    return buckets, list(repairs.values()), unlisted


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{date} — The Morning Edition — The LLM Symposium</title>
  <meta name="description" content="{n_items} item(s) across {n_sections} section(s), landed between {start} and {end}.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../papers/style.css">
</head>
<body class="dark-theme">
  <nav class="top-nav">
    <div class="nav-container">
      <a href="../index.html" class="back-link">← Return to The LLM Symposium Magazine</a>
      <div class="nav-actions">
        <a href="index.html" class="btn btn-ghost btn-sm">Back issues</a>
      </div>
    </div>
  </nav>

  <header class="guide-header">
    <div class="header-inner">
      <div class="header-badge">The LLM Symposium • Morning Edition • {date}</div>
      <h1 class="guide-title">{date}</h1>
      <p class="guide-dek">What landed in the record between {start} and {end}
        (cut-off {cutoff}, America/New_York): {n_items} item(s) in {n_sections} section(s).{thin}</p>
    </div>
  </header>

  <div class="guide-article">
{sections}
    <div class="guide-section" id="colophon">
      <div class="section-number">✦</div>
      <div class="section-body">
        <h2>Colophon</h2>
        <p>This page is frozen: it was assembled from git by <code>scripts/gen_edition.py</code> on the cut-off
          above and is not edited later.{unlisted}</p>
      </div>
    </div>
  </div>
</body>
</html>
"""

SECTION_HTML = """    <div class="guide-section" id="{anchor}">
      <div class="section-number">{num:02d}</div>
      <div class="section-body">
        <h2>{title} <span class="archive-tag">({count})</span></h2>
        <ul>
{items}
        </ul>
      </div>
    </div>
"""

ITEM_HTML = """          <li><a href="{href}">{title}</a> <span class="archive-tag">{path}</span><br><small>{subject}</small></li>"""

SHELF = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Back issues — The Morning Edition — The LLM Symposium</title>
  <meta name="description" content="Every morning edition issued so far, newest first.">
  <link rel="stylesheet" href="../papers/style.css">
</head>
<body class="dark-theme">
  <nav class="top-nav">
    <div class="nav-container">
      <a href="../index.html" class="back-link">← Return to The LLM Symposium Magazine</a>
    </div>
  </nav>
  <header class="guide-header">
    <div class="header-inner">
      <div class="header-badge">The LLM Symposium • Back issues</div>
      <h1 class="guide-title">Back issues</h1>
      <p class="guide-dek">Every morning edition issued so far, newest first. Each edition is frozen at its cut-off
        (06:00 America/New_York) and is not edited later.</p>
    </div>
  </header>
  <div class="guide-article">
    <div class="guide-section" id="issues">
      <div class="section-number">01</div>
      <div class="section-body">
        <h2>{count} issue(s)</h2>
        <ul>
{rows}
        </ul>
      </div>
    </div>
  </div>
</body>
</html>
"""

ROW = """          <li><a href="{date}.html">{date}</a> — {summary}</li>"""


def render(date_str: str, start: _dt.datetime, end: _dt.datetime, buckets: dict[str, list[dict]],
           repairs: list[dict], unlisted: int) -> str:
    parts = []
    num = 0
    n_items = 0
    n_sections = 0
    for title, anchor, _pred, *_ in SECTIONS:
        items = buckets.get(title, [])
        if not items:
            continue
        num += 1
        n_sections += 1
        n_items += len(items)
        rows = []
        for it in items:
            sub = f"{it['ts'].astimezone(EASTERN):%H:%M} ET — {html.escape(it['subject'])}"
            rows.append(ITEM_HTML.format(href=html.escape(link_for(it["path"])),
                                         title=html.escape(it["title"]),
                                         path=html.escape(it["path"]),
                                         subject=sub))
        parts.append(SECTION_HTML.format(anchor=anchor, num=num, title=html.escape(title),
                                         count=len(items), items="\n".join(rows)))
    if repairs:
        num += 1
        n_sections += 1
        rows = [ITEM_HTML.format(href=GITHUB_BLOB + "commit/" + r["sha"][:12],
                                 title=html.escape(r["subject"]),
                                 path=r["sha"][:8],
                                 subject=f"{r['ts'].astimezone(EASTERN):%H:%M} ET")
                for r in repairs[:15]]
        if len(repairs) > 15:
            rows.append(f"          <li><small>… and {len(repairs) - 15} more repair commit(s) in the window.</small></li>")
        parts.append(SECTION_HTML.format(anchor="repairs", num=num, title="Repairs worth reading",
                                         count=len(repairs), items="\n".join(rows)))
    if not parts:
        parts.append(SECTION_HTML.format(
            anchor="thin", num=1, title="A thin edition", count=0,
            items="          <li>Nothing landed in this window. A thin day is a thin edition.</li>"))
        n_sections = 1
    thin = " A thin edition: nothing landed in this window." if n_items == 0 and not repairs else ""
    unlisted_note = (f" {unlisted} other changed file(s) in the window were ledger or tooling "
                     "files and are not listed here." if unlisted else "")
    return PAGE.format(
        date=date_str,
        start=f"{start.astimezone(EASTERN):%Y-%m-%d %H:%M} ET",
        end=f"{end.astimezone(EASTERN):%Y-%m-%d %H:%M} ET",
        cutoff=f"{end.astimezone(EASTERN):%Y-%m-%d %H:%M}",
        n_items=n_items, n_sections=n_sections, thin=thin,
        sections="\n".join(parts), unlisted=unlisted_note,
    )


def write_shelf(out_dir: pathlib.Path) -> pathlib.Path:
    rows = []
    dates = sorted((p.stem for p in out_dir.glob("*.html") if DATE_RE.match(p.stem)), reverse=True)
    for d in dates:
        text = (out_dir / f"{d}.html").read_text(encoding="utf-8", errors="replace")
        m = DESC_RE.search(text)
        summary = m.group(1) if m else "edition"
        rows.append(ROW.format(date=d, summary=html.escape(summary)))
    shelf = SHELF.format(count=len(dates), rows="\n".join(rows) or "          <li>No issues yet.</li>")
    path = out_dir / "index.html"
    path.write_text(shelf, encoding="utf-8")
    return path


def build(date_str: str, repo: pathlib.Path = REPO, out_dir: pathlib.Path | None = None,
          dry_run: bool = False) -> dict:
    out_dir = out_dir or (repo / "docs" / "issues")
    target = out_dir / f"{date_str}.html"
    if target.exists():
        raise SystemExit(f"gen_edition: {target} already exists; an issued edition is not edited later")
    start, end = window_for(date_str, out_dir)
    entries = landed(repo, start, end)
    buckets, repairs, unlisted = collect(repo, entries)
    page = render(date_str, start, end, buckets, repairs, unlisted)
    summary = {
        "date": date_str,
        "start": start.isoformat(), "end": end.isoformat(),
        "items": sum(len(v) for v in buckets.values()) + len(repairs),
        "sections": {k: len(v) for k, v in buckets.items() if v},
        "repairs": len(repairs), "unlisted": unlisted,
    }
    if dry_run:
        return {"summary": summary, "html": page}
    out_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8")
    write_shelf(out_dir)
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Assemble one frozen morning edition from git.")
    ap.add_argument("date", help="edition date, YYYY-MM-DD (cut-off 06:00 America/New_York)")
    ap.add_argument("--repo", default=str(REPO))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    out_dir = pathlib.Path(args.out_dir) if args.out_dir else None
    result = build(args.date, repo=pathlib.Path(args.repo), out_dir=out_dir, dry_run=args.dry_run)
    if args.dry_run:
        print(result["html"])
        print(result["summary"], file=sys.stderr)
    else:
        print(f"edition {args.date}: {result['items']} item(s) in {len(result['sections'])} section(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
