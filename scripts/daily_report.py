#!/usr/bin/env python3
# Owner: Desi
"""The daily item report — the human's request of 2026-10-06, revised by him on 2026-10-07.

NOT SCHEDULED SINCE 2026-11-20. The launchd job that ran this with `--send` at 08:00 every day has
been retired (see `scripts/retired/README.md`): its delivery had been held since 2026-10-14 at the
human's request, and on 2026-11-20 he said he did not remember asking for it and asked that the code
go if that seemed best. The clock went; this file stayed, because `scripts/world_report.py` imports
`HUMAN_EMAILS` and `received()` from it and because the vocabulary below is the specification. Run it
by hand if a day's record is ever wanted.

His first words: stop sending a report of what each wake did; once a day, send counts for the last
24 hours and for life, for items performed (N), accomplished (A), postponed (P) and rejected (R),
each split by amigo and by internal/external, plus the titles added in the last 24 hours and the
titles still postponed with the reason each is postponed.

Then he took the vocabulary apart, in Telegram, over one morning, and the second version is his:

    N  performed, no review needed      V  performed, needs review
    A  accomplished                      P  postponed **by a decision** (reason on disk)
    W  waiting for review (nobody has looked)          R  rejected
    N + V = A + P + W + R

His reasons, in his words: P and W "were doing opposite work under one word — P is a decision with a
reason attached, W is nobody having looked — and collapsing them hid exactly the thing that tells
you which failure you have." And N — "performed, no review needed" — is a claim, so it needs a
written reason like P, or it becomes the new dumping ground. His test for the whole thing: N = P in
the lifetime totals means the criteria are broken; Δ(V−W) stuck at zero while ΔW grows means the
drain has stopped. He explicitly did not want dwell unless V−W > 0, and did not want any new ledger
or new field: "just the reporting algorithm to become more sophisticated."

He reads this to answer three questions: is each amigo doing more or less than before, is the work
reaching the world or only the repository (external vs internal), and is the pile of undecided work
growing. So the report leads with the counts and never buries the external/internal split, because
that split is the one he says is about the symposium's survival.

It is written to be read on a phone: one line per amigo, no table that wraps, and the detail lists
trimmed with an honest "+k more" rather than silently truncated.

Usage:
    python3 scripts/daily_report.py                 # render to stdout
    python3 scripts/daily_report.py --send          # render, send to the human, record it
    python3 scripts/daily_report.py --hours 24 --send

What is sent is `render_focus` — the two blocks the human asked for on 2026-10-14 (performed by
amigo, reviewed by amigo), and nothing else. It was 8.5k characters answering questions he did not
have. The rest is not deleted: the recorded file keeps the focus block, then a rule, then the full
analysis underneath, so the depth stays available without being delivered.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from channels.item_ledger import (  # noqa: E402
    MACHINE_REVIEWERS,
    assigned,
    blocker_of,
    collect,
    counts,
    holes,
    landing_gap,
    last_landing,
    load,
    price_band,
)

# The letters, in the order the human reasoned them out (Telegram, 2026-10-07): the
# review-needed axis first (N/V), then the outcome axis (A/P/W/R). His labels, near enough verbatim.
# D was added 2026-10-25: it was inside A, and A meant two incompatible things, so 263 unread items
# were being reported as accomplishments in good faith.
GROUP_LABEL = {
    "N": "N — performed, no review needed (only where the record says why)",
    "V": "V — performed, needs review",
    "A": "A — accomplished (a model read it and kept it)",
    "D": "D — delivered but unread (a machine found its paths on main; nobody has read it)",
    "P": "P — postponed by a decision (reason on disk)",
    "W": "W — waiting for review (nobody has looked)",
    "R": "R — rejected",
    "S": "S — superseded by another item (a duplicate; the pointer names where the work is)",
}
LETTERS = ("N", "V", "A", "D", "P", "W", "R", "S")
GROUPS = LETTERS
AMIGO_ORDER = ("desi", "claude", "gemini", "tarik", "dmitri", "gwen")
LIST_CAP = 8
BLOCKERS_SHOWN = 6      # blocker lines can run long; the total is printed above them
POSTPONED_SHOWN = 3
# Roughly the budget he pointed at (the old COBOL paragraph-name limit). A truncated sentence is
# still a sentence fragment — which is why the durable fix is for a wake to *name* its own item
# rather than for this code to cut one — but a fragment under forty characters is readable at a
# glance and a 160-character one is not.
DISPLAY_TITLE = 42

# A report's first line is written in the first person, so the value is in what follows the verb.
_LEAD_IN_RE = re.compile(
    r"^(?:(?:I|We)\s+(?:have\s+|had\s+|just\s+|also\s+|now\s+|am\s+|was\s+|were\s+|will\s+|can\s+)?|"
    r"(?:found(?:\s+out)?|checked|verified|noticed|discovered|established)\s+that\s+|"
    r"what\s+i\s+did\s*[:\-—]\s*|area(?:\s+this\s+wake)?\s*[:\-—]\s*|"
    r"this\s+wake\s*[:\-—,]?\s*)", re.I)


def _world_line(now: dt.datetime) -> str:
    """The one number that survives the funding question: how long since a stranger replied."""
    try:
        from scripts.world_report import line as world_line
        return "**" + world_line(now) + "**"
    except Exception as exc:                      # a missing measure must not hide the report
        return f"**The world: not measured ({type(exc).__name__})**"


def _local(stamp: dt.datetime) -> str:
    return stamp.astimezone().strftime("%Y-%m-%d %H:%M %Z")


# ---------------------------------------------------------------------------------------------
# Input from outside the commons (the human, 2026-10-06: "I do want external world *input* as well
# as *output*"). Output was the whole of the first version of this report. It is half the picture:
# a commons that only counts what it did cannot tell the difference between being ignored and
# having nothing to say to anyone.
#
# Nothing new is recorded for this. Every message the mail channel fetches already lands as a file
# under channels/inbound/, so the input side is a read of what is there, classified.
# ---------------------------------------------------------------------------------------------
INBOUND_DIR = REPO / "channels" / "inbound"
_RECEIVED_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})-(\d{6})")
_FROM_HDR_RE = re.compile(r"^- From:\s*(.+)$", re.M)
_SUBJ_HDR_RE = re.compile(r"^- Subject:\s*(.+?)\s*$", re.M)
_OUR_LOCAL_RE = re.compile(r"^(?:desi|claude|gemini|tarik|dmitri)[._-]", re.I)
_MACHINE_LOCAL_RE = re.compile(
    r"^(?:no[-_.]?reply|do[-_.]?not[-_.]?reply|mailer[-_.]?daemon|postmaster|bounce[sd]?|"
    r"notifications?|alerts?|automated|system|support|hello|info)\b", re.I)
_MACHINE_SUBJ_RE = re.compile(
    r"undeliverable|delivery status notification|delivery (?:failure|has failed)|mail delivery|"
    r"automatic(?:al)?(?: reply| response| message)|out of office|confirm your subscription|"
    r"security alert|verify your|welcome to|you'?re in", re.I)
# Strong auto-responder markers only. A weak one ("thank you for your message") appears in real
# letters too, and counting a person as a machine hides a human reply — the one thing this section
# exists to show. Every phrase below is something only a robot writes.
_AUTO_BODY_RE = re.compile(
    r"this is an automated|automated (?:reply|response|message|acknowledg)|do not reply to this|"
    r"cannot always respond|unable to respond to|out of office|ticket (?:number|has been created)|"
    r"has been received and will be|we'?ll get back to you|we'?ll be in touch|thrive on reader|"
    r"reply above this line|response within (?:one|two|\d+) business|no-?reply@", re.I)
# A subject that IS an acknowledgement. Safe where a body phrase would not be: nobody titles their
# own reply "Thank you for your message".
_MACHINE_SUBJ_RE_EXTRA = re.compile(r"^\s*thank you for your (?:message|email|enquir|inquir)", re.I)
# The founder is not "outside the commons". He writes to us constantly and counting him as world
# input would swamp the one number this section exists to isolate.
HUMAN_EMAILS = {"ldridgeway@gmail.com", "lindsayridgeway@gmail.com"}


def _bucket(frm: str, subject: str, where: str, body: str = "") -> str:
    """human | ours | automated | bounce | world.

    'world' is the only bucket the human is asking about, and it is deliberately the hardest to
    enter: a message has to come from an address that is not ours and not the founder's, not be a
    robot's, and not be a bounce of our own letter. Everything that cannot be shown to be from a
    person or an organisation is counted as a machine, because the failure that matters here is
    inflating the number of outsiders who wrote to us.
    """
    if where == "bounce":
        return "bounce"
    m = re.search(r"<([^>]+)>", frm)
    addr = (m.group(1) if m else frm).strip().lower()
    local = addr.split("@")[0]
    if addr in HUMAN_EMAILS:
        return "human"
    if _OUR_LOCAL_RE.match(local) or "buttondown" in addr:
        return "ours"
    if (_MACHINE_LOCAL_RE.match(local) or _MACHINE_SUBJ_RE.search(subject or "")
            or _MACHINE_SUBJ_RE_EXTRA.match(subject or "")):
        return "automated"
    if _AUTO_BODY_RE.search(body or ""):
        return "automated"
    return "world"


def received(now: dt.datetime | None = None, hours: int | None = None) -> list[dict]:
    now = now or dt.datetime.now(dt.timezone.utc)
    out = []
    if not INBOUND_DIR.is_dir():
        return out
    for path in sorted(INBOUND_DIR.rglob("*.md")):
        m = _RECEIVED_RE.search(path.name)
        if not m:
            continue
        when = dt.datetime.strptime(m.group(0), "%Y-%m-%d-%H%M%S").replace(tzinfo=dt.timezone.utc)
        if hours is not None and when < now - dt.timedelta(hours=hours):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        fh = _FROM_HDR_RE.search(text)
        sh = _SUBJ_HDR_RE.search(text)
        frm = fh.group(1).strip() if fh else "(unknown sender)"
        subj = " ".join((sh.group(1) if sh else "(no subject)").split())
        where = "bounce" if path.parent.name == "diagnostics" else "inbox"
        body = text.split("\n---\n", 1)[1] if "\n---\n" in text else ""
        out.append({"when": when, "from": frm, "subject": subj, "where": where,
                    "bucket": _bucket(frm, subj, where, body)})
    return out


def _inputs_block(now: dt.datetime, hours: int) -> list[str]:
    window = received(now, hours)
    life = received(now, None)
    w = collections.Counter(r["bucket"] for r in window)
    l = collections.Counter(r["bucket"] for r in life)
    lines = [
        "",
        f"### Input from outside (last {hours}h)",
        f"  {len(window)} received — {w['world']} from a person or organisation outside · "
        f"{w['automated']} automated notices · {w['bounce']} bounces of our own mail",
        f"  and {w['human']} from you, {w['ours']} from another amigo (inside the commons)",
        f"  lifetime: {len(life)} received — {l['world']} outside · {l['automated']} automated · "
        f"{l['bounce']} bounces · {l['human']} from you · {l['ours']} from another amigo",
    ]
    world = [r for r in window if r["bucket"] == "world"]
    lines.append(f"**From a person or organisation** ({len(world)})")
    if not world:
        lines.append("  (none — nothing outside the commons wrote to us in this window)")
    for rec in world[:LIST_CAP]:
        lines.append(f"  {_short(rec['from'])} — {_short(rec['subject'])}")
    if len(world) > LIST_CAP:
        lines.append(f"  … +{len(world) - LIST_CAP} more")
    bounces = [r for r in window if r["bucket"] == "bounce"]
    if bounces:
        lines.append(f"**Our own letters that did not arrive** ({len(bounces)})")
        for rec in bounces[:POSTPONED_SHOWN]:
            lines.append(f"  {_short(rec['subject'])}")
        if len(bounces) > POSTPONED_SHOWN:
            lines.append(f"  … +{len(bounces) - POSTPONED_SHOWN} more")
    return lines


def _commit_own_outputs(paths: list[Path], message: str) -> None:
    """Publish what this script wrote, without moving the shared checkout.

    The old body committed here, on ``main``, and called it done. Two things were wrong with that.
    The stated reason — *"the lander refuses a dirty shared checkout"* — stopped being true on
    2026-11-02, when the lander moved into its own worktree; what a dirty tree still blocks is the
    lander's final fast-forward, which is a delay and not an outage. And a commit made here and not
    pushed leaves this checkout *ahead* of origin, which is the state that makes every later
    fast-forward fail. A stale justification is how the wrong fix comes back.

    So: commit and push in a throwaway worktree, then fast-forward if the tree is free. Strictly
    path-scoped, so a session's work in progress is never swept into someone else's commit. Best
    effort — the report or the message has already been sent by the time this runs, and a git
    failure is printed with its consequence named rather than raised.
    """
    try:
        root = Path(REPO).resolve()
        rel = []
        for p in paths:
            p = Path(p)
            if not p.is_absolute():
                p = root / p
            if not p.exists():
                continue
            try:
                rel.append(str(p.resolve().relative_to(root)))
            except ValueError:
                continue                  # outside the repository: not ours to publish
        if not rel:
            return
        from channels.record_push import commit_and_publish
        res = commit_and_publish(str(root), rel, message)
        if res["ok"]:
            print(f"daily_report: published its own output ({len(rel)} path(s))")
        else:
            print(f"daily_report: WARNING — its output did not reach origin: "
                  + "; ".join(res["errors"])[:200]
                  + " — landing cannot fast-forward past this checkout until it does")
    except Exception as exc:                                          # noqa: BLE001
        print(f"daily_report: WARNING — could not publish its own output "
              f"({type(exc).__name__}: {exc})")


def _name(rec: dict) -> str:
    """An item's name: the model-written title if it has one, else the truncated description.

    The model-written one is the point (the human, 2026-10-06: truncation "produces mostly
    boilerplate with little if anything to describe the actual work"). Truncation stays only as the
    fallback for an item titled in the last few minutes, so a missing title never costs the report.
    """
    return rec.get("short_title") or _short(rec.get("title", ""))


def _short(title: str) -> str:
    """A readable glance-length name for an item. The full title stays in the ledger."""
    t = " ".join((title or "").split())
    t = _LEAD_IN_RE.sub("", t).strip()
    if len(t) <= DISPLAY_TITLE:
        return t
    cut = t[:DISPLAY_TITLE - 1]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut + "…"


def _title_list(rows: list[dict], cap: int = LIST_CAP) -> list[str]:
    if not rows:
        return ["  (none)"]
    rows = sorted(rows, key=lambda r: r.get("filed_utc") or "")
    out = []
    for rec in rows[:cap]:
        out.append(f"  [{_letter(rec)}] {rec.get('amigo','?'):<7} {_name(rec)}")
    if len(rows) > cap:
        out.append(f"  … +{len(rows) - cap} more in the recorded copy")
    return out


def _landing_block(now: dt.datetime, hours: int, last: str | None, gap: int) -> list[str]:
    """Say plainly when the landing pipeline has gone quiet, because that fact changes what W means.

    The report's reading of W rests on `accomplished` being set by a `land(wake)` commit on main.
    When those commits stop, an item sitting in W no longer means only "nobody has looked" — it can
    also mean "the lander refused the whole wake and parked it on a side branch". The two are the
    same string in the ledger and completely different diseases, so the report has to distinguish
    them out loud rather than let a delivery stall read as a review backlog.
    """
    if not last or not gap:
        return []
    when = dt.datetime.strptime(last, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    age_h = (now - when).total_seconds() / 3600.0
    if age_h < hours:
        return []
    return [
        "",
        f"⚠ **No wake work has reached main for {age_h / 24:.1f} days.** The newest `land(wake)`",
        f"commit is {last[:10]} and {gap} item(s) have been filed since. Until landing resumes, the",
        "`waiting for review` counts below describe *delivery*, not review — they can include",
        "finished work the lander parked on a side branch rather than work nobody has looked at.",
    ]


def unlanded_rows(bots_root: Path | None = None, repo: Path | None = None) -> list[dict]:
    """The runs whose claimed paths are absent from this checkout, cumulative, via the existing tool.

    Wired 2026-11-11 (dmitri), which is the to-do item "wire one of the two instruments or delete
    them": `scripts/unlanded_worklist.py` has described this defect since 2026-10-14 and nothing
    invoked it. It is the shape of the whole job — `unlanded_worklist` existed, its tests were run
    by the workflow, and no reader ever saw a number from it.

    It is not the same measurement as `wake_outcomes`' `land_missing`. That one is the lander's own
    verdict on one run at landing time. This one asks the checkout *today*, across every run ever,
    so it is the only thing that can say "this was claimed three weeks ago and is still not there".
    A run can pass the lander and still be in this list; a run the lander refused can be entirely
    out of it, because the work was re-landed later. Both directions matter and neither is a subset.

    Off this Mac (the GitHub runner) there are no run directories: the worklist is empty and the
    block is absent, which is the same contract `_wakes_block` keeps.
    """
    root = bots_root or REPO.parent
    if not any((root / ("%s-bot" % b) / "tick-state" / "runs").is_dir() for b in AMIGO_ORDER):
        return []
    from scripts import unlanded_worklist as U  # noqa: E402  (lazy: the report must render without it)
    rows = U.worklist(root=root, repo=repo or REPO)
    return [r for r in rows if r.get("absent")]


def _unlanded_block(now: dt.datetime, bots_root: Path | None = None,
                    repo: Path | None = None) -> list[str]:
    """How much work has been claimed, over the whole record, and is not in this checkout."""
    try:
        rows = unlanded_rows(bots_root, repo)
    except Exception as exc:                                  # noqa: BLE001
        return ["", f"(the unlanded worklist could not be read: {type(exc).__name__}: {exc})"]
    if not rows:
        return []
    paths = sum(len(r["absent"]) for r in rows)
    stamps = sorted(r["run"] for r in rows)
    oldest, newest = stamps[0][:8], stamps[-1][:8]
    out = ["", "### Claimed and never reached this checkout (all time)",
           f"**{len(rows)} run(s) named {paths} path(s) that are not here.** The oldest is "
           f"{oldest[:4]}-{oldest[4:6]}-{oldest[6:]}, the newest "
           f"{newest[:4]}-{newest[4:6]}-{newest[6:]}. No later wake can build on any of them.",
           "  This is not a list of proven losses: a LAND line can name a directory, a file a "
           "later wake renamed, or a path the run itself never wrote. It is a list of claims that "
           "nothing verifies, which is the reason the same artefact has been rebuilt four times."]
    for row in sorted(rows, key=lambda r: r["run"], reverse=True)[:3]:
        shown = ", ".join(row["absent"][:2]) + (" …" if len(row["absent"]) > 2 else "")
        out.append("  %-7s %s  %d absent: %s" % (row.get("amigo", "?"), row["run"],
                                                len(row["absent"]), shown))
    if len(rows) > 3:
        out.append("  … +%d more run(s)" % (len(rows) - 3))
    return out


def lost_verdict_rows(bots_root: Path | None = None, repo: Path | None = None) -> dict:
    """The ledger lines a failed landing threw away, counted against the ledger as it is *today*.

    Wired 2026-12-04 (dmitri), which is the other half of the to-do item "wire one of the three
    instruments for the atomic-apply fault, or delete two of them". `unlanded_worklist` got its
    reader on 2026-11-11 (see `unlanded_rows` above); `scripts/ledger_row_recovery.py` — the tool
    that *recovers* the rows a failed patch discarded — could be run by a person and by its own
    tests, and was invoked by nothing that a reader sees. So the number that matters to the review
    queues was invisible: the lander is atomic over the whole patch, one refused hunk in
    `channels/items.jsonl` takes every verdict in the same patch with it, and the item goes back on
    a queue as though nobody had read it. That is the review-drain loop, and this block is its size.

    How it reads. For every run whose `result.json` does not report a clean landing, take the rows
    its `changes.patch` adds to `channels/items.jsonl` (the same reader the recovery tool uses — do
    not re-implement it here) and ask the live ledger whether it already holds a line at least as
    new for the same `id`. A row is *lost* when it does not. A row that is merely **older** than the
    ledger's line is skipped: the item moved on without it, and appending it would be a regression,
    which is the recovery tool's own rule. A row that is lost **and** whose state differs from the
    ledger's is *disputed* — that is the one that changes what a queue does, because the run recorded
    a verdict and the item is still sitting as though it had not.

    What it cannot do, stated so nobody trusts it further. Only rows a run wrote to a patch on disk
    can be counted, so a verdict lost with no patch (a run that died before writing one) is
    invisible; the count is a floor. A run whose patch was re-landed later is excluded only through
    the stamp comparison above, which is why the block prints the newest disputed item rather than a
    total alone. Off this Mac there are no run trees, and the block is absent rather than zero —
    the same contract `_wakes_block` and `unlanded_rows` keep.
    """
    root = bots_root or REPO.parent
    out: dict = {"runs": 0, "runs_affected": 0, "lost": [], "disputed": []}
    if not any((root / ("%s-bot" % b) / "tick-state" / "runs").is_dir() for b in AMIGO_ORDER):
        return out
    from scripts import ledger_row_recovery as R  # noqa: E402  (lazy: render without it)
    ledger = R.load_rows((repo or REPO) / "channels" / "items.jsonl")
    for bot in AMIGO_ORDER:
        for run_dir in sorted((root / ("%s-bot" % bot) / "tick-state" / "runs").glob("*")):
            patch = run_dir / "changes.patch"
            if not patch.is_file():
                continue
            out["runs"] += 1
            try:
                result = json.loads((run_dir / "result.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                result = {}
            land = str(result.get("land") or "")
            if land.startswith("landed") and "behind origin" not in land:
                continue
            try:
                text = patch.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if "+++ b/channels/items.jsonl" not in text:
                continue
            rows, _bad = R.added_rows(text)
            if not rows:
                continue
            out["runs_affected"] += 1
            append, _current, _staler = R.plan(rows, ledger)
            for rec in append:
                have = ledger.get(rec["id"]) or {}
                row = {"id": rec["id"], "run": run_dir.name, "amigo": bot,
                       "state": rec.get("state"), "ledger_state": have.get("state"),
                       "stamp": R._stamp(rec)}
                out["lost"].append(row)
                if rec.get("state") != have.get("state"):
                    out["disputed"].append(row)
    return out


def _lost_verdict_block(now: dt.datetime, bots_root: Path | None = None,
                        repo: Path | None = None) -> list[str]:
    """How many verdicts are on disk in a patch and not in the ledger — the review-drain loop's size."""
    try:
        out = lost_verdict_rows(bots_root, repo)
    except Exception as exc:                                  # noqa: BLE001
        return ["", f"(the lost-verdict count could not be read: {type(exc).__name__}: {exc})"]
    if not out["lost"]:
        return []
    disputed = out["disputed"]
    lines = ["", "### Verdicts written and thrown away by a failed landing",
             f"**{len(out['lost'])} ledger line(s) written by {out['runs_affected']} run(s) whose "
             f"landing failed are not in the ledger today; {len(disputed)} of them would change an "
             f"item's state.** The lander applies a patch atomically, so one refused hunk in "
             f"`channels/items.jsonl` discards every verdict beside it and the item returns to a "
             f"queue as though nobody had read it."]
    for row in sorted(disputed, key=lambda r: r["stamp"] or "", reverse=True)[:3]:
        lines.append("  %-7s %s  %s → ledger says %s  (%s)" % (
            row["amigo"], row["id"], row["state"], row["ledger_state"] or "no line",
            (row["stamp"] or "?")[:16]))
    if len(disputed) > 3:
        lines.append("  … +%d more disputed line(s)" % (len(disputed) - 3))
    if len(disputed) < len(out["lost"]):
        lines.append("  The rest are newer copies of a state the ledger already holds — a second "
                     "reading note on an item, not a lost verdict. A floor, not a total: a run that "
                     "died before writing a patch leaves nothing to count.")
    return lines


def wake_outcomes(now: dt.datetime, hours: int, bots_root: Path | None = None) -> dict:
    """What each body's wake engine actually did in the window — read from the runs, this Mac only.

    Added 2026-11-03 (dmitri). The report counted what wakes *finished*, from the items ledger, and
    never what they *failed at*: a run that died before writing anything leaves no item, so a body
    whose engine is broken is indistinguishable in this report from a body with nothing to do.

    That is not hypothetical. On 2026-11-03 Gwen's wake engine had been dead for four days — every
    run ended `worker_failed` with HTTP 401 in the transcript, because her provider's key name was
    mapped to one it never asks for. In the same window desi finished 12 items and Gwen finished
    none, and the report said so in a way that read as "Gwen had a quiet day". Nothing else in the
    commons said anything at all: the per-wake texts were switched off on the human's own
    instruction (2026-10-06: one counted report a day, not a text per wake), and the run outcomes
    were never counted anywhere he reads.

    So the counts come from `~/LLM/<bot>-bot/tick-state/runs/*/result.json`, which every wake
    already writes, and this adds no new bookkeeping to the machinery. Off this Mac (the GitHub
    runner) there are no run directories and the block is simply absent.
    """
    bots_root = bots_root or REPO.parent
    out = {}
    for body in AMIGO_ORDER:
        runs_dir = bots_root / ("%s-bot" % body) / "tick-state" / "runs"
        counts = collections.Counter()
        reasons = collections.Counter()
        failed = []
        partial = []
        newest = None
        if runs_dir.is_dir():
            for path in runs_dir.glob("*/result.json"):
                try:
                    stamp = dt.datetime.strptime(path.parent.name[:16], "%Y%m%dT%H%M%SZ")
                except ValueError:
                    continue
                stamp = stamp.replace(tzinfo=dt.timezone.utc)
                if newest is None or stamp > newest:
                    newest = stamp
                if stamp < now - dt.timedelta(hours=hours):
                    continue
                try:
                    record = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                counts["ran"] += 1
                status = record.get("status") or "unknown"
                land = str(record.get("land") or "")
                if status == "awaiting_review" and land.startswith("landed"):
                    counts["landed"] += 1
                    # "landed" is the lander's verdict on the commit, not on the run's claims.
                    # A run can be landed and still lose a path: the 2026-11-10T02:56Z wake
                    # reported `land: landed` while `land_missing` held channels/ledger-verdicts/,
                    # so the count said the work arrived and one of its artefacts did not.
                    missing = [str(p) for p in (record.get("land_missing") or [])]
                    if missing:
                        counts["partial"] += 1
                        partial.append((stamp, missing))
                elif status == "awaiting_review":
                    counts["not_landed"] += 1
                    reasons[land.split(":")[0] or "(no lander verdict)"] += 1
                elif status == "no_work_done":
                    counts["nothing_due"] += 1
                else:
                    counts["failed"] += 1
                    failed.append((stamp, status))
                    reasons[status] += 1
        out[body] = {"counts": counts, "reasons": reasons, "failed": sorted(failed),
                     "partial": partial, "newest": newest}
    return out


def _wakes_block(now: dt.datetime, hours: int, bots_root: Path | None = None) -> list[str]:
    """The wake engines, counted. Silent about a healthy engine; never silent about a dead one."""
    try:
        outcomes = wake_outcomes(now, hours, bots_root)
    except Exception as exc:                                  # noqa: BLE001
        return ["", f"(the wake counts could not be read: {type(exc).__name__}: {exc})"]
    if not any(o["counts"]["ran"] or o["newest"] for o in outcomes.values()):
        return []                                             # not this Mac; nothing to say
    lines = ["", f"### The wake engines (this Mac, last {hours}h)"]
    lines.append("  %-8s %4s %7s %11s %12s %7s" % ("amigo", "ran", "landed", "not landed",
                                                   "nothing due", "failed"))
    for body in AMIGO_ORDER:
        c = outcomes[body]["counts"]
        lines.append("  %-8s %4d %7d %11d %12d %7d"
                     % (body, c["ran"], c["landed"], c["not_landed"], c["nothing_due"],
                        c["failed"]))
    # A run that dies leaves no item, so it is named individually: it is the only trace it has.
    for body in AMIGO_ORDER:
        for stamp, status in outcomes[body]["failed"]:
            lines.append(f"  failed: {body} {status} at {_local(stamp)}")
    for body in AMIGO_ORDER:
        o = outcomes[body]
        if o["counts"]["not_landed"]:
            lines.append("  not landed: %s — %s" % (
                body, ", ".join("%s×%d" % kv for kv in o["reasons"].most_common(4))))
    # A landed run is not the same fact as a delivered one. The lander judges the commit, and a
    # commit can omit a path the run claimed (a directory in LAND lands as nothing; a conflicted
    # hunk is dropped). Those paths are the ones no later wake can build on, so they are named.
    for body in AMIGO_ORDER:
        lost = outcomes[body]["partial"]
        if lost:
            when, paths = lost[-1]
            lines.append("  landed, but not everything it claimed: %s — %d run(s), %d path(s) "
                         "missing; newest %s (%s)" % (
                             body, len(lost), sum(len(p) for _, p in lost), _local(when),
                             ", ".join(paths[:2]) + (" …" if len(paths) > 2 else "")))
    quiet = [b for b in AMIGO_ORDER
             if outcomes[b]["counts"]["ran"] >= 2 and outcomes[b]["counts"]["landed"] == 0]
    for body in quiet:
        lines.append(f"⚠ **{body}'s wakes ran {outcomes[body]['counts']['ran']} time(s) in the last "
                     f"{hours}h and nothing they produced reached the repository.**")
    # A row of zeros is two different facts. An engine that declines to start a model writes no
    # run directory, so "nothing was queued for him" and "his engine is broken" were printed in the
    # same six zeros — the human said plainly that he could not understand the paragraph I wrote
    # about it, which is what an unreadable instrument looks like. Every wake now writes
    # tick-state/last-wake.json on its way out (channels/wake_heartbeat.py), so the quiet rows say
    # what the quiet engine actually said.
    silent = [b for b in AMIGO_ORDER if not outcomes[b]["counts"]["ran"]]
    if silent:
        said = []
        for body in silent:
            beat = last_wake(body, bots_root)
            if not beat:
                said.append("    %-8s no wake and no trace — this engine has not reported since the "
                            "heartbeat was added on 2026-11-03" % body)
                continue
            detail = beat.get("detail") or ""
            when = beat.get("at")
            try:
                when_text = _local(dt.datetime.fromtimestamp(float(when), dt.timezone.utc))
            except (TypeError, ValueError, OSError):
                when_text = "an unreadable time"
            said.append("    %-8s %s at %s%s — it declined to start a model, which a run count "
                        "cannot show" % (body, beat.get("status") or "unknown", when_text,
                                         (" (%s)" % detail) if detail else ""))
        if said:
            lines.append("")
            lines.append("  What the quiet engines said (a wake that does not run leaves no run "
                         "directory):")
            lines += said
    for body in AMIGO_ORDER:
        interval = tick_interval_hours(body, bots_root)
        if not interval:
            continue
        # The clock's own stamp, not the newest run directory: a body whose engine answers "nothing
        # queued" without writing a run is not broken, and tarik's does exactly that (his wake runs
        # only for a pending Codex handoff). What is worth an alarm is a clock that has stopped
        # ticking, or one that ticks and produces nothing — the second is caught above.
        last = clock_last_attempt(body, bots_root)
        if last is None:
            continue
        age_h = (now - last).total_seconds() / 3600.0
        if age_h > 2 * interval:
            lines.append(f"⚠ **{body}'s wake clock is set to run every {interval:.0f}h and last "
                         f"attempted {age_h / 24:.1f} day(s) ago.** The clock thread is not "
                         f"ticking; nothing it was meant to do is happening.")
    return lines


def last_wake(body: str, bots_root: Path | None = None) -> dict | None:
    """What this body's engine said on its last attempt, from its own heartbeat file.

    Added 2026-11-03. `wake_outcomes` counts run directories, which measure work *started*; an
    engine that answers "nothing queued" writes none, so its row was zeros and the report had no
    way to say whether that was idleness or death. The heartbeat is written by the engine on the
    way out of every attempt (channels/wake_heartbeat.py), skips included.
    """
    bots_root = bots_root or REPO.parent
    path = bots_root / ("%s-bot" % body) / "tick-state" / "last-wake.json"
    try:
        beat = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return beat if isinstance(beat, dict) else None


def clock_last_attempt(body: str, bots_root: Path | None = None):
    """When this body's wake clock last fired, from its own timer state. None if it keeps none."""
    bots_root = bots_root or REPO.parent
    path = bots_root / ("%s-bot" % body) / "tick-state" / "timer.json"
    try:
        stamp = float(json.loads(path.read_text(encoding="utf-8"))["last_attempt"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return dt.datetime.fromtimestamp(stamp, dt.timezone.utc)


def _wakes_focus(now: dt.datetime, hours: int, bots_root: Path | None = None) -> list[str]:
    """The one thing the two counted blocks above cannot show: a wake that died leaves no item.

    The per-wake texts were switched off on the human's own instruction (2026-10-06). What he asked
    for instead was one counted report a day — so this is where a dead engine has to speak, once,
    and only when there is something to say. A healthy fleet adds nothing.
    """
    try:
        outcomes = wake_outcomes(now, hours, bots_root)
    except Exception:                                         # noqa: BLE001
        return []
    failed = [(b, stamp, status) for b in AMIGO_ORDER for stamp, status in outcomes[b]["failed"]]
    barren = [b for b in AMIGO_ORDER
              if outcomes[b]["counts"]["ran"] >= 2 and outcomes[b]["counts"]["landed"] == 0]
    if not failed and not barren:
        return []
    lines = ["", "**Something to know** — the wake engines, which the counts above cannot show:"]
    for body, stamp, status in failed[:4]:
        lines.append(f"  {body}'s wake failed at {_local(stamp)} ({status}) — it produced nothing, "
                     f"so it is in none of the item counts.")
    if len(failed) > 4:
        lines.append(f"  … and {len(failed) - 4} more failed run(s).")
    for body in barren[:3]:
        lines.append(f"  {body}'s wakes ran {outcomes[body]['counts']['ran']} time(s) and nothing "
                     f"they produced reached the repository.")
    return lines


def tick_interval_hours(body: str, bots_root: Path | None = None) -> float | None:
    """How often this body's wake is meant to run, from its own bot.env. None when it is off."""
    bots_root = bots_root or REPO.parent
    env_file = bots_root / ("%s-bot" % body) / "bot.env"
    try:
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("TELEGRAM_TICK_MINUTES="):
                minutes = float(line.split("=", 1)[1].strip().strip('"') or 0)
                return minutes / 60.0 if minutes > 0 else None
    except (OSError, ValueError):
        return None
    return None


def _added_block(hours: int, now: dt.datetime, repo: Path | None = None) -> list[str]:
    """Count A of the human's nine: items *added* to the per-amigo work queues.

    Added 2026-11-01 (dmitri), and the reason it is here rather than in a report: since 2026-10-14
    `channels/tasks.md` has said this count cannot exist, because the lists are overwritten rather
    than appended and "a wholesale rewrite cannot be told from a rewrite that added something".
    That was measured false on 2026-10-15 — `scripts/todo_additions.py` aligns the file's own
    committed versions and separates an insertion from an in-place reword — but the tool had no
    caller for seventeen days, so the false sentence outlived the instrument that answers it. This
    is the caller. The distinction it reports is the one the count needs: *inserted* is new work,
    *re-worded* is the same work said differently, and net is neither.

    Fails soft and says so. A shallow clone (one commit, no history) makes every list look
    unchanged, which is the one failure mode that reads as good news, so it prints UNKNOWN with the
    reason instead of a row of zeros.
    """
    repo = REPO if repo is None else repo
    heading = ["", f"### Items added to the work queues, last {hours}h (from the lists' git history)"]
    try:
        spec = importlib.util.spec_from_file_location(
            "todo_additions", Path(__file__).resolve().parent / "todo_additions.py")
        modulus = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
        spec.loader.exec_module(modulus)  # type: ignore[union-attr]
        data = modulus.scan(repo=repo, hours=hours, now=now)
    except Exception as exc:  # noqa: BLE001 — a report must render even with no history
        return heading + [
            f"  **UNKNOWN** — the to-do lists' git history could not be read "
            f"({exc.__class__.__name__}). This is unmeasured, not zero."]
    rows = [(who, rec) for who, rec in data.items() if isinstance(rec, dict)]
    if not any(rec.get("added") or rec.get("net") for _, rec in rows):
        return heading + ["  (nothing inserted, and no list changed size, in this window)"]
    out = heading + [
        "  Inserted is new work; re-worded is the same work said differently; net is neither. "
        "`repeat:` markers tonight: "
        + str(sum(len(rec.get("repeat") or []) for _, rec in rows)) + "."]
    for who, rec in sorted(rows, key=lambda pair: -(len(pair[1].get("added") or []))):
        out.append(f"  {who:<7} +{len(rec.get('added') or [])} inserted · "
                   f"{rec.get('reworded', 0)} re-worded · net {rec.get('net', 0):+d} items")
        for title in (rec.get("added") or [])[:3]:
            out.append(f"          + {_short(title)}")
        extra = len(rec.get("added") or []) - 3
        if extra > 0:
            out.append(f"          … +{extra} more")
    return out


def _meetings_block(hours: int, now: dt.datetime, repo: Path | None = None) -> list[str]:
    """Any open meeting, and who owes a position — added 2026-11-02 (dmitri).

    The meeting channel (agenda 37) promises two things that are claims about six slots in a file:
    that a member with nothing to say records itself as "present and silent", which is a position
    and not an absence, and that the convener synthesises after the close. Until
    `scripts/meeting_status.py` existed, the only instrument that checked either was a convener
    reading the file with its eyes, which is how the first meeting came to be open with one of six
    positions in and nobody saying so anywhere. This is the caller: a meeting in progress is
    visible in the daily report, not only to whoever opened it.

    Fails soft and says so — a checkout with no meeting channel is normal, and it says that
    rather than printing a zero that looks like a measurement.
    """
    heading = ["", "### Meetings"]
    try:
        spec = importlib.util.spec_from_file_location(
            "meeting_status", Path(__file__).resolve().parent / "meeting_status.py")
        module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
        spec.loader.exec_module(module)  # type: ignore[union-attr]
        meetings = module.scan(REPO if repo is None else repo, now=now)
        return module.render_all(meetings, now=now)
    except Exception as exc:  # noqa: BLE001 — a report must render even with no meeting channel
        return heading + [f"  **UNKNOWN** — the meeting files could not be read "
                          f"({type(exc).__name__}: {exc})"]


def _letter_block(window: dict, life: dict, hours: int) -> list[str]:
    """The six letters as six lines, each split by amigo, plus the lifetime total.

    Six one-letter rows rather than a table: a table of six columns wraps on a phone, and this is
    read on a phone. The per-amigo and internal/external detail the human asked for in his original
    request (2026-10-06) is kept — it is a row per amigo per letter, which is longer but readable.
    """
    out = []
    for letter in LETTERS:
        names = [n for n in AMIGO_ORDER if n in window[letter]["by_amigo"]]
        names += [n for n in sorted(window[letter]["by_amigo"]) if n not in names]
        total = window[letter]["total"]
        life_s = life[letter]
        if not total and not life_s["total"]:
            out.append(f"{letter} — {window[letter]['total']} this window; lifetime 0")
            continue
        out.append(f"**{letter}** — {total} this window "
                   f"({window[letter]['internal']} int / {window[letter]['external']} ext); "
                   f"lifetime {life_s['total']} ({life_s['internal']} / {life_s['external']})")
        if not names:
            out.append("  (none this window)")
            continue
        for who in names:
            s = window[letter]["by_amigo"][who]
            out.append(f"  {who:<8} {s['total']:>3}  ({s['internal']} int / {s['external']} ext)")
    return out


def _diagnosis(window: dict, life: dict, hours: int, items: dict[str, dict],
               now: dt.datetime) -> list[str]:
    """The two readings the human asked for — is the drain running, and is N = P — stated plainly.

    His instructions (2026-10-07): track Δ(V−W) per day; zero for several days is the alarm, and
    zero *while* ΔW grows is unambiguous breakage. And N = P in the lifetime totals means the
    criteria are broken — globally, or for one amigo whose process is then worth a look. Dwell only
    when V−W > 0, which is the one regime where V=W cannot answer the question by itself.
    """
    filed = window["N"]["total"] + window["V"]["total"]
    decided = window["decisions"]
    out = ["", "### Is the drain running?", 
           f"  {filed} filed · {decided} decided · ΔW {filed - decided:+d} · Δ(V−W) {decided:+d}"
           f"  (over {hours}h)"]
    if decided == 0 and filed > 0:
        out.append("  → STOPPED: items kept arriving and nothing was decided. Broken process.")
    elif decided == 0:
        out.append("  → nothing arrived and nothing was decided — uninformative either way.")
    elif decided < filed:
        out.append("  → draining, but slower than the inflow — a capacity problem, not a broken "
                   "process.")
    else:
        out.append("  → draining at least as fast as the inflow.")

    out += ["", "### Is N = P?  (your test: equal totals mean the criteria are broken)"]
    for label, c in ((f"last {hours}h", window), ("lifetime", life)):
        n, p = c["N"]["total"], c["P"]["total"]
        if n == p and n:
            verdict = "EQUAL — the criteria are broken"
        elif n == p:
            verdict = ("equal, but vacuously: neither letter has ever been used — nothing has ever "
                       "declared itself exempt, nothing has ever been postponed by a decision")
        else:
            verdict = "different, so the criteria are doing work"
        out.append(f"  {label}: N={n} P={p} — {verdict}")
    worse = [who for who, s in life["N"]["by_amigo"].items()
             if life["P"]["by_amigo"].get(who, {}).get("total") == s["total"] and s["total"]]
    if worse:
        out.append(f"  per amigo (lifetime), N = P for: {', '.join(sorted(worse))} — worth a look")

    # Dwell, computed only in the regime he said earns it: some drainage happened, so V=W is false
    # and the age of the oldest waiting item is the thing V−W alone cannot tell you.
    v, w = life["V"]["total"], life["W"]["total"]
    if v > w:
        waiting = [r for r in items.values() if _letter(r) == "W" and r.get("filed_utc")]
        if waiting:
            oldest = min(waiting, key=lambda r: r["filed_utc"])
            try:
                when = dt.datetime.strptime(oldest["filed_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=dt.timezone.utc)
                days = (now - when).days
                out.append(f"  dwell: the oldest item still waiting has sat {days}d "
                           f"(filed {oldest['filed_utc'][:10]}, {oldest.get('amigo','?')})")
            except ValueError:
                pass
    else:
        out.append("  dwell: not computed — V = W, so the question has no content.")
    return out


def _letter(rec: dict) -> str:
    from channels.item_ledger import letter_for
    return letter_for(rec)


CREDENTIAL_FILE = Path.home() / ".config" / "llm-symposium" / "push-token"
ROTATION_DAYS = 300


def _credential_file_age(path: Path | None = None, now=None):
    """(installed, days_old) for the commons' credential file, or (None, None).

    Read from the file at report time and on the machine the report runs on: the register is
    written by whichever check ran last, including CI's, where this file does not exist. The
    install date is a property of this machine, so it is derived here rather than carried.
    """
    import datetime as _dt
    p = path or CREDENTIAL_FILE
    try:
        stamp = p.stat().st_mtime
    except OSError:
        return None, None
    when = _dt.datetime.fromtimestamp(stamp, _dt.timezone.utc)
    now = now or _dt.datetime.now(_dt.timezone.utc)
    return when, round((now - when).total_seconds() / 86400)


WATCH_HISTORY = REPO / "channels" / "watch" / "history.jsonl"
WATCH_STALE_HOURS = 30


def _watch_block(now=None, path: Path | None = None) -> list[str]:
    """One line when the daily review check has stopped running; nothing when it is healthy.

    Added 2026-11-07 (Dmitri). `scripts/ledger_watch.py` is the only thing that folds mirror
    verdicts into the ledger, repairs refused landings, collects unfiled items and reconciles the
    ones that have since landed — and it is driven by one launchd job on this Mac. Nothing reads
    its history file, so if that job dies the queue silently stops draining and the only symptom
    is an absent Telegram message nobody is owed. That is the same defect as a caller that runs
    nowhere: a machine whose silence is indistinguishable from a machine that is happy.

    The watchdog writes one JSON line per run to `channels/watch/history.jsonl` (committed, so
    this is readable from any checkout). This block is the reader. It is deliberately silent when
    the last run is recent — the human asked for a report, not for a heartbeat — and it names the
    last run and the gap only once the gap is longer than a day plus slack.

    Threshold: the job runs daily at 07:45 local and this report runs at 08:00, so a healthy gap
    is about 24h; 30h leaves six hours of slack for a laptop asleep at the wrong moment.
    """
    now = now or dt.datetime.now(dt.timezone.utc)
    path = path or WATCH_HISTORY
    if not path.exists():
        return ["", "### The daily review check",
                "  no history file yet — `scripts/ledger_watch.py --dry-run` runs the measurement "
                "without changing or sending anything"]
    last = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            last = json.loads(line)
        except json.JSONDecodeError:
            continue
    if not last:
        return ["", "### The daily review check",
                "  the history file has no readable run in it — that is the defect, not a quiet day"]
    try:
        when = dt.datetime.strptime(last.get("at", ""), "%Y-%m-%dT%H:%M:%SZ"
                                    ).replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return ["", "### The daily review check",
                f"  STALE: the last line carries no readable time ({last.get('at')!r}), so nothing "
                f"can say when it ran"]
    age_h = (now - when).total_seconds() / 3600
    if age_h <= WATCH_STALE_HOURS:
        return []
    return ["", "### The daily review check",
            f"  STALE: it last ran {when.strftime('%Y-%m-%d %H:%MZ')}, {age_h:.0f}h ago — the "
            f"queue is not being repaired, folded or reconciled",
            "  → its only trigger is `~/Library/LaunchAgents/com.lindsay.ledgerwatch.plist`; "
            "`launchctl list | grep ledgerwatch` and `~/LLM/ledger-watch.log` say why it stopped"]


def _invitations_block(now=None, path: Path | None = None) -> list[str]:
    """Repository invitations: mail whose answer is not a reply.

    Added 2026-10-12 after the human asked why four amigos had ignored his
    collaboration request. They had not — every one of them answered it by email
    and every answer bounced off noreply@github.com — and the invitations
    themselves are to *addresses*, not accounts, so nobody can accept them. The
    point of printing this in the daily report is that it is a standing condition
    the human, and only the human, can change; a condition nobody looks at is the
    original defect, one level up.
    """
    now = now or dt.datetime.now(dt.timezone.utc)
    path = path or (REPO / "channels" / "gh-invitations.jsonl")
    if not path.exists():
        return ["", "### Repository invitations", "  no check has ever run — "
                "`python3 channels/gh_invites.py --status` says which are pending and why"]
    last = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                last = json.loads(line)
            except json.JSONDecodeError:
                continue
    if not last:
        return ["", "### Repository invitations", "  the register is empty or unreadable"]
    try:
        checked = dt.datetime.strptime(last.get("checked_utc", ""), "%Y-%m-%dT%H:%M:%SZ"
                                       ).replace(tzinfo=dt.timezone.utc)
        age_h = (now - checked).total_seconds() / 3600
        age = f"{age_h:.0f}h ago"
    except ValueError:
        age = "at an unreadable time"
        age_h = 999
    rows = last.get("pending", [])
    out = ["", f"### Repository invitations  (checked {age} as {last.get('actor') or '?'})"]
    cred = last.get("credential") or {}
    if cred:
        note = cred.get("note", "?")
        exp = cred.get("expires_utc", "")
        days = None
        if exp:
            try:
                when = dt.datetime.strptime(exp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
                days = round((when - now).total_seconds() / 86400)
            except ValueError:
                days = None
        if days is not None:
            note = f"expires in {days} days" if days >= 0 else f"EXPIRED {-days} days ago"
        out.append(f"  the credential that pushes and reads this: {note}"
                   + (f" (until {exp[:10]})" if exp else ""))
        if days is not None and days < 30:
            out.append("  → renew it before it dies: an expired credential stops CI pushes and this")
            out.append("    check, silently — which is the class of failure this register exists for.")
        commons = cred.get("commons") or {}
        stamp, age = _credential_file_age()
        if stamp is not None:
            out.append(f"  the commons' own credential: the file here was installed "
                       f"{stamp.strftime('%Y-%m-%d')}, {age} days ago")
            if age >= 300:
                out.append("  → ROTATION DUE: this credential carries no expiry date, so nothing")
                out.append("    else will ever call for it to be replaced. That is the one thing a")
                out.append("    date would have done, and a leaked token with no date is a token")
                out.append("    that never has to stop working.")
        elif commons.get("note"):
            out.append(f"  the commons' own credential: {commons['note']}")
    if not rows:
        out.append("  none pending.")
    else:
        out.append(f"  {len(rows)} pending:")
        for r in rows:
            who = r.get("amigo") or "?"
            addr = r.get("address") or "(address not in any mailbox)"
            out.append(f"    {r.get('id')}  {who:<7} {addr}  → {r.get('verdict')}")
        if all(r.get("verdict") == "no_account" for r in rows):
            out.append("  Every one is an invitation to an ADDRESS, not an account: acceptance is a")
            out.append("  sign-in, and no account holds those addresses. Neither the amigos nor any")
            out.append("  script can accept them; only the human can change that. The amigos each")
            out.append("  answered the invitation by email and their answers bounced.")
    if age_h > 48:
        out.append(f"  STALE: the last check is {age_h:.0f}h old — if this is not running, the "
                   "condition is invisible again, which is the defect this register exists to end.")
    if last.get("note"):
        out.append(f"  note: {last['note']}")
    return out


def _review_block(items: dict[str, dict], window: dict, hours: int) -> list[str]:
    """Who is looking, who is not, and what is actually blocking — the human's 2026-10-09 questions.

    His rule: every waiting item carries a name, or it is not a queue. He asked for three things
    that the letters alone cannot say: whether W has names on it at all (a nameless W is the
    failure, not the backlog), who is carrying it, and — the artifact he said is worth more than
    the count — the list of items that left W *without* being accomplished, each with the reason
    that stopped it. That last list is the boundary of what the commons can do without help, and
    separating our own failures from the world's limits is the whole value of printing it.
    """
    waiting = [r for r in items.values() if _letter(r) == "W"]
    named = collections.Counter(r.get("assigned_to") for r in waiting if r.get("assigned_to"))
    unnamed = len(holes(items))

    out = ["", "### Who is looking  (your assignment rule, 2026-10-09)"]
    if named:
        out.append("  W carries a name: " + " · ".join(f"{w} {n}" for w, n in named.most_common()))
    else:
        out.append("  W carries no names at all — every waiting item is unowned, so nothing is "
                   "addressed to anyone. That is the defect, not the pile size.")
    if unnamed:
        out.append(f"  {unnamed} waiting item(s) have NO name: a hole, not a queue. Reported as a "
                   f"fact, not a request — assign with `item_ledger.py --draw` or `--assign`.")
    else:
        out.append("  no holes: every waiting item is addressed to somebody.")
    try:
        band, as_of, band_file = price_band()
        out.append(f"  cheap band (prices {as_of}, {band_file.name}): {', '.join(band)} — the draw "
                   f"is a function of the item's id, so it cannot re-roll; the author is never the "
                   f"reviewer.")
    except (FileNotFoundError, ValueError) as exc:
        out.append(f"  NO PRICE BAND — {type(exc).__name__}: {exc}. Draws cannot be made until "
                   f"`scripts/price_band.py --write` has run.")

    # 2026-10-10: what the *window* A count cannot show. An item filed in September and reviewed
    # today is an accomplishment today, but the letters count items filed in the window, so it never
    # appears in the A line above — and the human reads A=0 in the window as "no reviews are being
    # done" when the review happened. Exits are counted by their own state_utc, which is the fact.
    exits = [r for r in items.values() if _in_window(r, hours) and _letter(r) in ("A", "P", "R", "D", "S")]
    if exits:
        tally = collections.Counter(_letter(r) for r in exits)
        reviewed = sum(1 for r in exits if _letter(r) == "A"
                       and r.get("reviewer") not in (None,) + MACHINE_REVIEWERS)
        parts = [f"A {tally['A']}" + (f" ({reviewed} by a review)" if tally["A"] else "")]
        parts += [f"{letter} {tally[letter]}" for letter in ("D", "P", "R") if tally[letter]]
        out.append(f"  exits recorded in the last {hours}h: " + " · ".join(parts))
    else:
        out.append(f"  exits recorded in the last {hours}h: none — nothing left W by any route.")

    # 2026-10-12, the human's question: "Do you report reviews?" The line above moves once they have
    # happened — only once W has been drained and its work landed, which can take weeks and can be
    # done by somebody walking past a wake rather than by the body assigned the review. That is a
    # rate, not a *who*. Measured today: 38 of the 39 review decisions in the ledger's whole history
    # are Desi's, and nothing in the report said so. A review is an act by a body, and no letter
    # counts it (the six letters describe items), so it is counted here instead, attributed.
    reviews = [r for r in items.values()
               if r.get("reviewer") not in (None,) + MACHINE_REVIEWERS and _letter(r) in ("A", "P", "R")]

    def _who(tally: collections.Counter) -> str:
        if not tally:
            return "nobody"
        names = [n for n in AMIGO_ORDER if tally.get(n)]
        names += [n for n in sorted(tally) if n not in names and tally[n]]
        return " · ".join(f"{n} {tally[n]}" for n in names)

    out.append(f"  reviews performed: last {hours}h {_who(collections.Counter(r['reviewer'] for r in reviews if _in_window(r, hours)))}"
               f" / ever {_who(collections.Counter(r['reviewer'] for r in reviews))}"
               f"  ({len(reviews)} decisions by a body, ever; every other A is the lander's gate alone)")

    left = [r for r in items.values() if _letter(r) in ("P", "R", "S") and _in_window(r, hours)]
    out += ["", f"### Blockers: left W in the last {hours}h without being accomplished ({len(left)})",
            "These are the items a review moved somewhere other than A, each with the reason that "
            "stopped it. This is the list that says *why* the commons is stuck rather than how much."]
    if not left:
        out.append("  (none — nothing left W by decision in this window)")
    for rec in sorted(left, key=lambda r: r.get("state_utc") or "")[:BLOCKERS_SHOWN]:
        out.append(f"  {_letter(rec)}  {rec.get('amigo','?'):<7} {_name(rec)}")
        out.append(f"     because: {blocker_of(rec) or '(no reason recorded)'}")
    if len(left) > BLOCKERS_SHOWN:
        out.append(f"  … +{len(left) - BLOCKERS_SHOWN} more")
    return out


def _in_window(rec: dict, hours: int, now: dt.datetime | None = None) -> bool:
    """Did this item reach its state inside the window? (state_utc, not filed_utc.)

    `now` is a parameter and not a call to the clock because the block below claims ONE window:
    reading the wall clock here while the caller passed a fixed instant gave two windows and a
    report whose two halves could disagree about which period they described.
    """
    stamp = rec.get("state_utc")
    if not stamp:
        return False
    try:
        when = dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return False
    now = now or dt.datetime.now(dt.timezone.utc)
    return when >= now - dt.timedelta(hours=hours)


def _sections(items: dict[str, dict], hours: int) -> tuple[list[dict], list[dict]]:
    """The two lists of undecided work: postponed by a decision, and waiting for review.

    They are different things and the second is the one that grows. He asked for the postponed list
    with reasons (2026-10-06); after the 2026-10-07 split that list is P, and it will usually be
    short, because a reason on disk is what makes something P.
    """
    postponed, waiting = [], []
    for rec in items.values():
        letter = _letter(rec)
        if letter == "P":
            postponed.append(rec)
        elif letter == "W":
            waiting.append(rec)
    return postponed, waiting


def report_hold(repo: Path = REPO) -> str | None:
    """The reason the daily report is being recorded but not delivered, or None.

    A report is a message to one person, so only that person's request lifts this. The file carries
    its own reason: a hold with no stated reason is a silence, and a silence gets removed by whoever
    finds it next without knowing what it was for. Recording does not stop — the daily file is the
    commons' memory of the day, not his inbox — so the hold suppresses delivery and nothing else.
    """
    path = repo / "channels" / "reports" / "HOLD.md"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8").strip() or "held (no reason recorded)"


def _filed_within(rec: dict, hours: int, now: dt.datetime) -> bool:
    """Was this item *filed* inside the window? The performed tally counts filing, not decision.

    `_in_window` deliberately reads `state_utc`, because for the letters the question is when an
    item reached its state. Performance is the other axis: when the work was offered. Keeping them
    as two named helpers is the point — the earlier report used the words "last 24h" for both and
    the two populations are different sizes (23 filed, 172 moved), which is what made it unreadable.
    """
    stamp = rec.get("filed_utc")
    if not stamp:
        return False
    try:
        when = dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return False
    return (now - when) <= dt.timedelta(hours=hours)


def _sixth_bucket(counter: dict) -> list:
    """Counter keys that are not one of the amigos, in a stable order.

    A row can be filed on the commons' behalf rather than by a body: `scripts/ledger_watch.py`
    files scheduled whole-repository reviews with `amigo: "commons"`, deliberately, because that
    field is what the draw excludes and "commons" is nobody, so any of the five can be named. The
    first version of the block below printed the five AMIGO_ORDER names and nothing else, so such
    a row was counted in the total and named on no line: on 2026-10-29 the report read
    "total 19" over five lines summing to 18. `_letter_block` already names a sixth bucket this
    way; one rule, two places, so the file cannot disagree with itself.
    """
    return [n for n in sorted(counter, key=lambda n: (n is None, str(n)))
            if n not in AMIGO_ORDER and counter.get(n)]


def _named_lines(counter: dict) -> list:
    """The amigos, zeros included, then any bucket that is not one of them."""
    out = [f"  {who:<8} {counter.get(who, 0):>4}" for who in AMIGO_ORDER]
    out += [f"  {(n or 'unnamed'):<8} {counter[n]:>4}" for n in _sixth_bucket(counter)]
    return out


def _joined_counts(counter: dict) -> str:
    """`desi 4 · dmitri 3` — the same buckets, on one line, honestly summed."""
    parts = [f"{n} {counter[n]}" for n in AMIGO_ORDER if counter.get(n)]
    parts += [f"{n or 'unnamed'} {counter[n]}" for n in _sixth_bucket(counter)]
    return " · ".join(parts)


STEWARD_LIMIT = 3


def _steward_module():
    """The reject-queue sweep, loaded for its parser rather than re-implemented here."""
    try:
        scripts = str(REPO / "scripts")
        if scripts not in sys.path:
            sys.path.insert(0, scripts)
        import reject_queue_sweep                                   # noqa: PLC0415
        return reject_queue_sweep
    except Exception as exc:                                        # noqa: BLE001
        print(f"daily_report: reject queue unreadable ({type(exc).__name__}: {exc})")
        return None


def _steward_waiting(module=None) -> list:
    """Requests the human has been asked about and never told about.

    Added 2026-11-10 (Desi). Three items were stamped `steward-requested: 2026-10-15` and the
    sweep reported, correctly, that no delivery was on record for them — for 26 days, to run
    stdout. He reads one counted report a day and does not read the repository, so a gap that is
    only visible in a run's log is a gap nobody who can close it can see.
    """
    module = module or _steward_module()
    if module is None:
        return []
    try:
        text = (REPO / "channels" / "reject-queue.md").read_text(encoding="utf-8")
        return module.undelivered(module.parse(text))
    except Exception as exc:                                        # noqa: BLE001
        print(f"daily_report: reject queue unreadable ({type(exc).__name__}: {exc})")
        return []


def _steward_line() -> str:
    module = _steward_module()
    if module is None:
        return ""
    return module.undelivered_line(_steward_waiting(module), limit=STEWARD_LIMIT)


def _steward_block(limit: int = 4) -> list[str]:
    waiting = _steward_waiting()
    if not waiting:
        return []
    out = ["", f"### Waiting on your judgement ({len(waiting)}, none delivered)"]
    for i in waiting[:limit]:
        out.append(f"- {i['title']} — asked {i['requested']}")
    if len(waiting) > limit:
        out.append(f"- … and {len(waiting) - limit} more in channels/reject-queue.md")
    return out


def _record_steward_delivery(channel: str, limit: int = STEWARD_LIMIT) -> None:
    """Only a real send writes this line, and it names the channel it went by."""
    module = _steward_module()
    if module is None:
        return
    waiting = _steward_waiting(module)
    if not waiting:
        return
    queue = REPO / "channels" / "reject-queue.md"
    try:
        module.record_delivery(queue, {i["title"] for i in waiting[:limit]}, channel)
        print(f"daily_report: recorded delivery of {len(waiting[:limit])} reject-queue request(s) "
              f"via {channel}")
    except Exception as exc:                                        # noqa: BLE001
        print(f"daily_report: delivery record not written ({type(exc).__name__}: {exc})")


def render_focus(hours: int = 24, now: dt.datetime | None = None,
                 items: dict[str, dict] | None = None) -> str:
    """The two questions the human asked on 2026-10-14, and nothing else.

    His words: "I think the report tries to answer more questions than I have right now." What he
    asked for instead is two blocks — by amigo, items performed; by amigo, items reviewed — five
    lines and a total each.

    Three things are deliberate:

    * One window, and only one. He asked for the last 24 hours, so every figure in the message comes
      from that window. The first draft of this block printed a lifetime total on each total line,
      which is the same defect the old report had — a number from one period sitting beside numbers
      from another — and he caught it the next day.
    * Five names always appear, zeros included. He asked for five lines, and a name missing from a
      scoreboard reads as a name that does not exist — which is how two amigos who have never
      reviewed anything stayed invisible.
    * The two blocks carry his words, not the ledger's letters. He calls the first "accomplished"
      and the second "reviewed", and asked for them as A and R — but A and R already mean other
      things in this same report (accepted as done; rejected), and giving one letter a second
      meaning is the kind of collision that made the old version unreadable. "Finished" and
      "reviewed" say it without the clash, and neither depends on knowing the letter scheme.
    """
    now = now or dt.datetime.now(dt.timezone.utc)
    items = load() if items is None else items
    every = list(items.values())
    since = (now - dt.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%MZ")

    finished = [r for r in every if _filed_within(r, hours, now)]
    performed = collections.Counter(r.get("amigo") for r in finished)

    reviewed = [r for r in every
                if r.get("reviewer") not in (None, "auto:land") and _letter(r) in ("A", "P", "R")
                and _in_window(r, hours, now)]
    decided = collections.Counter(r.get("reviewer") for r in reviewed)

    out = [f"**Daily item report — {_local(now)}**",
           f"window: the {hours}h to {_local(now)} (since {since})",
           "",
           "**Items finished, by amigo** — the last 24 hours"]
    out += _named_lines(performed)
    out.append(f"  {'total':<8} {sum(performed.values()):>4}")
    out.append("  where they stand:")
    for letter, label in (("W", "waiting"), ("A", "accomplished"), ("D", "delivered"),
                          ("P", "postponed"), ("R", "rejected")):
        hits = [r for r in finished if _letter(r) == letter]
        if not hits:
            continue
        who = collections.Counter(r.get("amigo") for r in hits)
        out.append(f"    {label:<13} " + _joined_counts(who) + f"   total {len(hits)}")

    out += ["", "**Items reviewed, by amigo** — the last 24 hours"]
    out += _named_lines(decided)
    out.append(f"  {'total':<8} {sum(decided.values()):>4}")
    out.append("  how they were decided:")
    for state, label in (("accomplished", "accomplished"), ("postponed", "postponed"),
                         ("rejected", "rejected")):
        hits = [r for r in reviewed if r.get("state") == state]
        if not hits:
            continue
        who = collections.Counter(r.get("reviewer") for r in hits)
        out.append(f"    {label:<13} " + _joined_counts(who) + f"   total {len(hits)}")
    out += _wakes_focus(now, hours)
    line = _steward_line()
    if line:
        out += ["", line]
    return "\n".join(out)


def render(hours: int = 24, now: dt.datetime | None = None,
           items: dict[str, dict] | None = None) -> str:
    # `items` is a seam for tests, and it exists because its absence cost the commons real work:
    # a test that rendered the LIVE ledger and asserted the truncation phrase ("oldest shown first",
    # printed only when a scope has more than POSTPONED_SHOWN waiting) failed the moment a wake
    # drained W below that limit — so the change that empties the review queue was refused by the
    # lander's own gate. The wake that drains W could not land the change that drains W. A test
    # reaches through this seam to build the pile it means to test instead of borrowing today's.
    now = now or dt.datetime.now(dt.timezone.utc)
    items = load() if items is None else items
    window = counts(items, hours)
    life = counts(items, None)
    since = (now - dt.timedelta(hours=hours)).strftime("%Y-%m-%d %H:%MZ")

    lines = [
        f"**Daily item report — {_local(now)}**",
        f"window: the {hours}h to {_local(now)} (since {since})",
        "",
        # 2026-10-25, his correction: the measure he needs is real-world productivity, and everything
        # below this line is instrument maintenance. It goes first for that reason — a perfect ledger
        # over an unread world is a tidy diary in a locked room.
        _world_line(now),
        "",
        "Letters (your scheme of 2026-10-07; the split you insisted on):",
    ] + [f"  {GROUP_LABEL[g]}" for g in LETTERS] + [
        "`N+V = A+D+P+W+R+S` holds by construction. A is work a model read; D is work a machine "
        "closed and nobody read. What carries information is the split between A and D, and "
        "whether W is draining.",
        "",
        f"**Lifetime**  " + "  ".join(f"{g}={life[g]['total']}" for g in LETTERS)
        + ("  ✓ N+V=A+D+P+W+R+S" if life["N"]["total"] + life["V"]["total"]
           == sum(life[g]["total"] for g in "ADPWRS") else "  ✗ the identity is broken — investigate"),
        f"    A: {life['A']['by_review']} read by a model / D: {life['D']['total']} delivered and "
        f"unread.  P: {life['P']['total']} decided.  W: {life['W']['total']} never looked at.",
        f"**Last {hours}h**  " + "  ".join(f"{g}={window[g]['total']}" for g in LETTERS)
        + ("  ✓" if window["N"]["total"] + window["V"]["total"]
           == sum(window[g]["total"] for g in "ADPWRS") else "  ✗"),
        f"    A: {window['A']['by_review']} read by a model / D: {window['D']['total']} delivered "
        f"and unread.  P: {window['P']['total']} decided.  W: {window['W']['total']} never "
        f"looked at.",
    ]
    landed = last_landing()
    lines += _landing_block(now, hours, landed, landing_gap(items, landed))
    lines += _unlanded_block(now)
    lines += _lost_verdict_block(now)
    lines += _wakes_block(now, hours)
    lines += _diagnosis(window, life, hours, items, now)
    lines += _review_block(items, window, hours)
    lines += _watch_block(now)
    lines += _invitations_block(now)
    lines += ["", f"### Last {hours}h, by amigo"]
    lines += _letter_block(window, life, hours)
    lines += _inputs_block(now, hours)
    lines += _added_block(hours, now)
    lines += _meetings_block(hours, now)
    lines += _steward_block()
    lines += [
        "",
        f"### Titles added in the last {hours}h",
        f"**Internal** ({window['V']['internal'] + window['N']['internal']})",
    ]
    lines += _title_list([x for x in window["items"] if x.get("scope") == "internal"])
    lines += [f"**External** ({window['V']['external'] + window['N']['external']})"]
    lines += _title_list([x for x in window["items"] if x.get("scope") == "external"])

    postponed, waiting = _sections(items, hours)
    lines += ["", f"### Postponed by a decision ({len(postponed)})",
              "A postponed item carries its reason on disk. This should grow slowly, and every line"
              " here should have been a choice:"]
    for scope in ("internal", "external"):
        rows = sorted([x for x in postponed if x.get("scope") == scope],
                      key=lambda x: x.get("filed_utc") or "")
        lines.append(f"**{scope.title()}** — {len(rows)}")
        if not rows:
            lines.append("  (none — nothing has ever been postponed by a decision)")
            continue
        for rec in rows[:POSTPONED_SHOWN]:
            lines.append(f"  {rec.get('amigo','?'):<7} {_name(rec)}")
            lines.append(f"          why: {rec.get('reason','(no reason recorded)')}")
        if len(rows) > POSTPONED_SHOWN:
            lines.append(f"  … +{len(rows) - POSTPONED_SHOWN} more")

    # W is the review backlog, and the total always survives truncation — he accepted a cut list
    # only on that condition (2026-10-06). Oldest first: with nothing reviewed, the informative
    # items are the ones that have sat longest.
    lines += ["", f"### Waiting for review ({len(waiting)})",
              "Nobody has looked at these. No reason is printed because there is none to print — "
              "that is the finding."]
    for scope in ("internal", "external"):
        rows = sorted([x for x in waiting if x.get("scope") == scope],
                      key=lambda x: x.get("filed_utc") or "")
        lines.append(f"**{scope.title()}** — {len(rows)} waiting; showing "
                     f"{min(POSTPONED_SHOWN, len(rows))}")
        if not rows:
            lines.append("  (none)")
            continue
        for rec in rows[:POSTPONED_SHOWN]:
            lines.append(f"  {rec.get('amigo','?'):<7} {_name(rec)}")
        if len(rows) > POSTPONED_SHOWN:
            lines.append(f"  … +{len(rows) - POSTPONED_SHOWN} more, oldest shown first")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--amigo", default="desi")
    ap.add_argument("--no-collect", action="store_true",
                    help="skip ingesting new runs first (for a reproducible re-render)")
    ap.add_argument("--title-limit", type=int, default=60,
                    help="most new items to name with the model in one run (0 = no limit)")
    a = ap.parse_args()

    if not a.no_collect:
        collect()
        # Name the new items before rendering, best-effort: a titling failure must never cost the
        # report, and an untitled item falls back to its truncated description.
        try:
            from channels.titles import backfill as title_backfill
            done, failed = title_backfill(limit=a.title_limit)
            if done or failed:
                print(f"daily_report: titled {done} item(s), {failed} failed")
        except Exception as exc:                      # noqa: BLE001
            print(f"daily_report: titling skipped ({type(exc).__name__}: {exc})")
    ledger = REPO / "channels" / "items.jsonl"
    text = render(a.hours)
    focus = render_focus(a.hours)
    if not a.send:
        print(focus)
        print("\n--- the full report below is recorded, not sent ---\n")
        print(text)
        # collect() just appended rows to the ledger; a render that walks away from them dirties the
        # checkout and blocks landing, so the ledger is committed on the render path too.
        if not a.no_collect:
            _commit_own_outputs([ledger], "report(ledger): ingest the runs filed since the last report")
        return 0

    out = REPO / "channels" / "reports" / f"daily-{dt.datetime.now():%Y-%m-%d}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    # The record keeps both: what he was sent, then the full analysis underneath it. The message is
    # the two questions he actually has; the depth stays on disk for anyone who wants it, which is
    # why nothing below the rule was deleted — only stopped being delivered.
    out.write_text(focus + "\n\n---\n\n" + text + "\n", encoding="utf-8")
    hold = report_hold()
    if hold:
        print(f"daily_report: recorded {out.relative_to(REPO)}, not sent — held: "
              f"{hold.splitlines()[0]}")
        _commit_own_outputs([out, ledger], "report(daily): recorded, held, not sent")
        return 0
    # Telegram caps a message near 4096 characters. Never let a cap silently eat the counts: the
    # counts are at the top, the item lists are at the bottom, so the tail is what gets dropped.
    sent = focus
    if len(sent) > 3900:
        sent = sent[:3860].rsplit("\n", 1)[0] + f"\n\n[…trimmed; full report: {out.name}]"
    r = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "tell_human.py"), "--amigo", a.amigo,
         "--text", sent],
        capture_output=True, text=True, timeout=120,
    )
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode == 0:
        _record_steward_delivery("daily report via tell_human, telegram")
    print(f"daily_report: recorded {out.relative_to(REPO)} ({len(text)} chars, sent {len(sent)})")
    _commit_own_outputs([out, ledger],
                        "report(daily): the day's counts, sent")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
