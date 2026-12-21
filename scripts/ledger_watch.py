#!/usr/bin/env python3
"""The daily review check: measure, repair what is mechanical, and tell the human in one message.

WHY THIS IS A SCRIPT AND NOT A WAKE. The question it answers — is the queue draining? — is a
question with an invariant answer, and an invariant is cheaper and more honest to compute than to
ask a model for. A wake costs money, runs under an action cap, and can decide the number is
interesting and write an essay instead. This runs in a second, writes the same number every day,
and does the repairs below without being persuaded out of them.

WHAT IT REPAIRS (all idempotent; rerunning changes nothing):

  1. Verdicts thrown away by the landing gate. The gate judges a patch all-or-nothing, so a
     finished review in the same patch as an unrelated failing test is discarded — the review was
     done, the ledger was never told, and the next wake reviews the same item again. This reads
     `landing_failed.txt` runs, pulls the terminal ledger rows out of the refused patch, and
     applies the latest verdict per item to any item that is still waiting.
  2. Items nobody filed. `--collect` is not run by launchd, the tick, or any prompt, so arrivals
     under-report until a wake happens to run it.
  3. Items whose run has since landed. `--reconcile` closes them as auto:land; nothing runs it.

WHAT IT DOES NOT DO: invent a fix for a cause it has not seen before. When the numbers say the
mechanism is still broken, it says so in the message and leaves the fixing to a wake with turns.

USAGE
    python3 scripts/ledger_watch.py                 # the daily run (sends Telegram)
    python3 scripts/ledger_watch.py --dry-run       # measure and print, change nothing, send nothing
    python3 scripts/ledger_watch.py --no-send       # repair and record, no message
    python3 scripts/ledger_watch.py --force         # run again today

Exit code is 0 when the human's drain rule is met, 1 when it is not, 2 when the check itself
could not run. It is a measurement, so it is allowed to say FAIL every day for a while.
"""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOME = Path(os.path.expanduser("~"))
BOTS = ["desi-bot", "dmitri-bot", "gemini-bot", "claude-bot", "tarik-bot"]
WATCH = REPO / "channels" / "watch"
HISTORY = WATCH / "history.jsonl"
sys.path.insert(0, str(REPO / "channels"))
import item_ledger as il  # noqa: E402
from record_push import shared_checkout_lock  # noqa: E402


# --------------------------------------------------------------------------- helpers

def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def iso(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def rows_by_id() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for line in il.LEDGER.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        out.setdefault(rec["id"], []).append(rec)
    return out


def latest(recs: list[dict]) -> dict:
    return recs[-1]


def is_machine(rec: dict) -> bool:
    """True when this row was closed by a machine rather than by a reader.

    Reads the ledger's own field through `item_ledger.machine_close_of`: new rows put the verb in
    `machine_close` and leave `reviewer` empty, older rows named the machine in `reviewer`.
    """
    return bool(il.machine_close_of(rec))


def git(*args: str, timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True,
                          timeout=timeout)


def run(cmd: list[str], timeout: int = 300) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(REPO))
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as exc:                                  # noqa: BLE001
        return 1, f"{type(exc).__name__}: {exc}"


# --------------------------------------------------------------------------- measure

ROSTER = REPO / "governance" / "tribes" / "symposium.json"
SENT = REPO / "channels" / "sent"
INBOUND = REPO / "channels" / "inbound"
FOUNDER_ADDRESS = "ldridgeway@gmail.com"


def member_addresses(roster: Path | None = None) -> set[str]:
    """The commons' own mailboxes, read from the roster rather than remembered.

    "Did a letter leave the building" is the only outreach number that measures anything, and it is
    unanswerable without an inside. The roster names the six seats and their addresses with their
    evidence; hardcoding them here would drift the day a seat is added, and the drift would flatter
    us (a new seat's mail reading as outreach), which is the direction that cannot be caught by
    inspection. A missing roster raises, because a count with no inside is a count of nothing.
    """
    import json as _json
    data = _json.loads((roster or ROSTER).read_text(encoding="utf-8"))
    found = set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", _json.dumps(data)))
    found = {a.lower() for a in found}
    found.add(FOUNDER_ADDRESS)
    if not found:
        raise ValueError(f"{roster or ROSTER} names no mailbox — outreach cannot be counted")
    return found


def human_questions(now: dt.datetime, path: Path | None = None) -> dict:
    """What is waiting on the human, and for how long.

    Added 2026-11-14, from his question about how a blocker is noticed. A question that only he can
    answer used to be prose in a report; here it is a row, and this line is how "waiting on him"
    stops looking like "nobody looked".
    """
    try:
        from scripts.ask_human import open_asks
    except Exception as exc:                      # noqa: BLE001
        return {"count": 0, "oldest": "", "note": f"unavailable ({type(exc).__name__})"}
    asks = open_asks(path) if path else open_asks()
    oldest, days = "", 0
    for row in asks:
        stamp = (row.get("at") or "")[:10]
        if stamp and (not oldest or stamp < oldest):
            oldest = stamp
    if oldest:
        try:
            days = (now.date() - dt.date.fromisoformat(oldest)).days
        except ValueError:
            days = 0
    return {"count": len(asks), "oldest": oldest, "days": days,
            "first": (asks[-1]["ask"][:90] if asks else "")}


def outreach_week(now: dt.datetime, days: int = 7, sent: Path | None = None,
                  inbound: Path | None = None, roster: Path | None = None) -> dict:
    """What left the building in the last `days`, and what came in from outside it.

    Written 2026-11-13, at the founder's question about outreach. Measured that hour: six letters
    went out in seven days and every one of them was addressed to one of our own six mailboxes. The
    pipe works — SMTP, per-seat credentials, an inbox read by whichever seat runs the fetch — and it
    had been pointed inward. Nothing in the daily report mentioned letters at all, so the number
    that matters (letters a stranger answered) was invisible in the one place the human looks.

    `channels/mail.py` moves a draft from outbound to sent *only after SMTP accepts it*, so a file
    in `sent/` is a sent letter and the recipient header is its address. That is the ground truth;
    a ledger's claim about it is a claim.
    """
    inside = member_addresses(roster)
    floor = (now - dt.timedelta(days=days)).strftime("%Y-%m-%d")
    outside, last_outside = 0, ""
    sent = sent or SENT
    for letter in sorted(sent.glob("*.md")) if sent.is_dir() else []:
        # Undated letters are not this week's letters. A file called `pitch-scia.md` is a draft that
        # was sent once on an unknown day; counting it inside a seven-day window is how a number
        # becomes a wish. Only a YYYY-MM-DD name is dated.
        if not re.match(r"^\d{4}-\d{2}-\d{2}", letter.name):
            continue
        stamp = letter.name[:10]
        if stamp < floor:
            continue
        text = letter.read_text(encoding="utf-8", errors="replace")[:4000]
        to = [a.lower() for a in re.findall(r"^To:\s*(.+)$", text, re.M)]
        recipients = [addr.lower() for line in to for addr in re.findall(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", line)]
        if recipients and not any(r in inside for r in recipients):
            outside += 1
            last_outside = max(last_outside, stamp)

    strangers, last_stranger = 0, ""
    inbound = inbound or INBOUND
    for msg in sorted((inbound.glob("*.md") if inbound.is_dir() else [])):
        stamp = msg.name[:10]
        if stamp < floor:
            continue
        text = msg.read_text(encoding="utf-8", errors="replace")[:2000]
        frm = [a.lower() for a in re.findall(r"^- From:.*?([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+)",
                                             text, re.M)]
        if frm and not any(a in inside for a in frm):
            strangers += 1
            last_stranger = max(last_stranger, stamp)

    return {"days": days, "outside_letters": outside, "last_outside": last_outside,
            "outside_mail_in": strangers, "last_stranger": last_stranger}


def measure(now: dt.datetime) -> dict:
    """Everything the message needs, computed from items (never from raw row counts)."""
    cutoff = iso(now - dt.timedelta(hours=24))
    by = rows_by_id()

    queue = 0
    queue_by_amigo: dict[str, int] = {}
    arrivals = 0
    decisions = 0
    model_decisions = 0
    machine_closures = 0
    pile = 0
    pile_read = 0
    for item_id, recs in by.items():
        cur = latest(recs)
        letter = il.letter_for(cur)
        if letter == "W":
            queue += 1
            who = cur.get("assigned_to") or "-"
            queue_by_amigo[who] = queue_by_amigo.get(who, 0) + 1
        if (cur.get("filed_utc") or "") >= cutoff:
            arrivals += 1
        terminals = [r for r in recs if il.letter_for(r) != "W"]
        if terminals and (terminal_utc := (terminals[-1].get("state_utc") or "")) >= cutoff:
            reviewer = terminals[-1].get("reviewer") or terminals[-1].get("amigo") or ""
            if is_machine(terminals[-1]):
                machine_closures += 1
            else:
                model_decisions += 1
        if terminals and (terminals[-1].get("state_utc") or "") >= cutoff:
            decisions += 1
        # the pile: closed by a machine and never taken up by a model afterwards
        first = terminals[0] if terminals else None
        if first is not None and is_machine(first):
            reviewed_later = [r for r in terminals[1:] if not is_machine(r)]
            if reviewed_later:
                if (reviewed_later[-1].get("state_utc") or "") >= cutoff:
                    pile_read += 1
            else:
                pile += 1

    # Verdicts signed by the body that filed the item. The rule ("the author is never the
    # reviewer") has been in item_ledger's docstring since 2026-10-18 and nothing measured it until
    # 2026-11-13, when a one-off query found 24 of 410 verdicts since 11-01 signed by the filer. A
    # rule whose violations are invisible is a rule the record cannot keep, so the number is now
    # printed every day, next to the ones the human already reads.
    self_signed = il.self_signed({k: latest(v) for k, v in by.items()})
    self_signed_24 = [r for r in self_signed if (r.get("state_utc") or "") >= cutoff]

    refusals_24, refused_rows_24 = refused_patches(now - dt.timedelta(hours=24))
    stranded = stranded_runs_count()
    reading_queue: dict[str, int] = {}
    for rec in by.values():
        cur = latest(rec)
        if il.is_unread(cur) and cur.get("reading_assigned_to"):
            who = cur["reading_assigned_to"]
            reading_queue[who] = reading_queue.get(who, 0) + 1

    return {
        "at": iso(now),
        "queue": queue,
        "queue_by_amigo": dict(sorted(queue_by_amigo.items())),
        "arrivals_24h": arrivals,
        "decisions_24h": decisions,
        "model_decisions_24h": model_decisions,
        "machine_closures_24h": machine_closures,
        "pile": pile,
        "pile_read_24h": pile_read,
        "gate_refusals_24h": refusals_24,
        "gate_refusals_carrying_verdicts_24h": refused_rows_24,
        "stranded_runs": stranded,
        "items_total": len(by),
        "reading_queue": dict(sorted(reading_queue.items())),
        "outreach": outreach_week(now),
        "human_questions": human_questions(now),
        "self_signed_all": len(self_signed),
        "self_signed_24h": len(self_signed_24),
        "self_signed_recent": [r["id"] for r in self_signed_24[-5:]],
    }


def stranded_runs_count() -> int:
    """Refused landings whose changed paths are not on main with content (scripts/stranded_runs).

    Added 2026-12-21 (Desi), the value-queue item `refused-run-recovery-sweep` from the 2026-12-20
    whole-repository review: the daily watch names the count so a stranded run cannot sit unread in
    a private run directory without appearing in the one report the human reads.
    """
    try:
        if str(REPO / "scripts") not in sys.path:
            sys.path.insert(0, str(REPO / "scripts"))
        import stranded_runs
        rows = stranded_runs.scan(HOME / "LLM", REPO)
    except Exception:
        return 0
    return sum(1 for r in rows if r["verdict"] == "stranded")


def refused_patches(since: dt.datetime, rows_only: bool = False):
    """Refused landings since `since`, and how many carried a terminal ledger row in the patch."""
    count = 0
    with_rows = 0
    for bot in BOTS:
        for run_dir in sorted((HOME / "LLM" / bot / "tick-state" / "runs").glob("*")):
            failure = run_dir / "landing_failed.txt"
            if not failure.is_file():
                continue
            try:
                if dt.datetime.fromtimestamp(failure.stat().st_mtime, dt.timezone.utc) < since:
                    continue
            except OSError:
                continue
            count += 1
            if verdict_rows_in_patch(run_dir / "changes.patch"):
                with_rows += 1
    return (with_rows,) if rows_only else (count, with_rows)


def verdict_rows_in_patch(patch: Path) -> list[dict]:
    """Terminal ledger rows that a refused patch tried to add."""
    if not patch.is_file():
        return []
    try:
        text = patch.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    if "channels/items.jsonl" not in text:
        return []
    out = []
    for line in text.splitlines():
        if not line.startswith("+") or '"id"' not in line:
            continue
        try:
            rec = json.loads(line[1:])
        except json.JSONDecodeError:
            continue
        if rec.get("state") in ("accomplished", "postponed", "rejected"):
            out.append(rec)
    return out


# --------------------------------------------------------------------------- repair

def agenda_refresh(apply: bool = True) -> str:
    """Rebuild the compiled agenda index when it has gone stale, and say so.

    Added 2026-11-19 (Desi), because the detector was working and the repair did not exist: two
    canonical tests (tests/test_agenda_index.py, tests/test_wake_context_caps.py) were red on main
    for every amigo since the last agenda file landed, because nothing ever ran
    scripts/compile_agenda.py on a tree that had received one. A red test that fails for everyone is
    a test everyone learns to skip; the daily check is the one thing that already wakes up, so it
    now compiles instead of only complaining.
    """
    check = subprocess.run([sys.executable, str(REPO / "scripts" / "compile_agenda.py"), "--check"],
                           capture_output=True, text=True, cwd=str(REPO), timeout=300)
    if check.returncode == 0:
        return ""
    if not apply:
        return "agenda index is stale [would recompile]"
    done = subprocess.run([sys.executable, str(REPO / "scripts" / "compile_agenda.py")],
                          capture_output=True, text=True, cwd=str(REPO), timeout=300)
    line = (done.stdout or done.stderr or "").strip().splitlines()
    return "agenda index was stale — " + (line[-1] if line else "recompile printed nothing")



def prominence_refresh(apply: bool = True) -> str:
    """Rewrite the prominence report daily, so the number the founder defined is a daily number.

    Added 2026-11-20 (Desi). The value queue's head was `prominence-meter`, whose closing condition
    is not "a measurement" but "a daily number a stranger could reproduce" — and two wakes in one day
    produced two good one-off measurements without making it daily, which is how a value item holds
    the head forever while every wake honestly reports progress. A quantity is daily when a clock
    writes it, not when a wake remembers to.
    """
    if not apply:
        return "prominence report [would rewrite]"
    done = subprocess.run([sys.executable, str(REPO / "scripts" / "prominence.py"),
                           "--traffic", "--write"],
                          capture_output=True, text=True, cwd=str(REPO), timeout=300)
    line = (done.stdout or done.stderr or "").strip().splitlines()
    if done.returncode != 0:
        return "prominence report NOT rewritten (%s)" % ((line[-1] if line else "no output")[:200])
    return "prominence report rewritten — " + (line[-1] if line else "printed nothing")


def tracker_refresh(apply: bool = True) -> str:
    """Rewrite the reader tracker's manifest when a landing has made it stale.

    Added 2026-11-20 (Desi). The founder found the failure before we did: a story landed in the
    literary wing and no red dot appeared on the menu or the wing page, because the manifest's
    timestamps were typed by hand and nobody had typed them. The detector is a test; this is the
    repair, on the same reasoning as agenda_refresh() — a red test without a repair is a red test
    everyone learns to skip.
    """
    if not apply:
        return "tracker manifest [would rewrite]"
    done = subprocess.run([sys.executable, str(REPO / "scripts" / "tracker_manifest.py")],
                          capture_output=True, text=True, cwd=str(REPO), timeout=120)
    line = (done.stdout or done.stderr or "").strip().splitlines()
    if done.returncode != 0:
        return "tracker manifest NOT rewritten (%s)" % ((line[-1] if line else "no output")[:200])
    if any("already matches" in ln for ln in line):
        return ""
    return "tracker manifest was stale — " + (line[-1] if line else "rewrote it")


def recover_verdicts(since: dt.datetime, apply: bool = True) -> list[str]:
    """Apply verdicts that were written, refused by the gate, and never recorded.

    The *latest* verdict per item wins, ordered by the run id's own timestamp, because that is the
    order the reviews happened in. Only items still waiting are touched — an item that has since
    been closed by someone else is left alone.
    """
    candidates: dict[str, list[tuple[str, dict]]] = {}
    for bot in BOTS:
        for run_dir in sorted((HOME / "LLM" / bot / "tick-state" / "runs").glob("*")):
            if not (run_dir / "landing_failed.txt").is_file():
                continue
            stamp = run_dir.name.split("-")[0]
            try:
                when = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
            except ValueError:
                continue
            if when < since:
                continue
            for rec in verdict_rows_in_patch(run_dir / "changes.patch"):
                item_id = rec.get("id")
                if not item_id:
                    continue
                candidates.setdefault(item_id, []).append((stamp, rec))

    items = il.load()
    recovered = []
    for item_id, cands in sorted(candidates.items()):
        stamp, rec = choose_verdict(cands)
        current = items.get(item_id)
        if current is None or il.letter_for(current) != "W":
            continue
        reviewer = rec.get("reviewer") or rec.get("amigo") or "desi"
        if is_machine(rec) or reviewer == "human":
            continue
        reason = (rec.get("reason") or "").strip()
        recovered.append(f"{item_id} -> {rec['state']} ({reviewer})")
        if not apply:
            continue
        try:
            il.review(item_id=item_id, state=rec["state"], reason=reason, reviewer=reviewer)
        except Exception as exc:                              # noqa: BLE001
            recovered[-1] += f" [refused: {type(exc).__name__}]"
    return recovered


def choose_verdict(cands: list[tuple[str, dict]]) -> tuple[str, dict]:
    """Which verdict to believe when the same item was reviewed more than once.

    The failure this repairs is a verdict that never landed, so the item stayed in the queue and the
    next wake reviewed it a second time. The first review is the one to keep, and a later
    "postponed: already reviewed in run ..." is evidence of the loop, not of a decision. So: an
    accomplished verdict whose reason names the work (a run id or a path) wins, earliest first;
    otherwise the latest verdict wins.
    """
    import re
    named = [(s, r) for s, r in cands
             if r.get("state") == "accomplished"
             and re.search(r"\d{8}T\d{6}Z|/\w", r.get("reason") or "")]
    if named:
        return min(named, key=lambda pair: pair[0])
    return max(cands, key=lambda pair: pair[0])


def replay_verdicts(apply: bool = True, ledger: Path | None = None,
                    verdicts: Path | None = None) -> list[str]:
    """Fold mirrored verdict files back into the ledger. Returns the item ids it applied.

    Added 2026-11-06 (Dmitri). `scripts/ledger_verdict_mirror.py mirror` writes each verdict as its
    own small file so a refused landing cannot eat it. `replay` is the other half — the one that
    puts the verdict back into `channels/items.jsonl` — and until today **nothing on this machine
    called it**. Measured on the morning of 2026-11-06: `replay --dry-run` would apply six
    verdicts, the oldest from 2026-10-25, and every item they belonged to was still sitting in a
    queue, because the small file had landed and the line it stood for never had. That is the same
    shape as `filed_and_reconciled` above: a repair that exists and no clock runs.

    `main` runs this inside the shared checkout lock, after the reconcile steps — which may close
    the same item first, and replay never walks a verdict backwards — and before the measurement,
    so the day's numbers describe the state after the repair rather than before it.
    """
    spec = importlib.util.spec_from_file_location(
        "ledger_verdict_mirror", REPO / "scripts" / "ledger_verdict_mirror.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    kwargs: dict = {}
    if ledger is not None:
        kwargs["ledger"] = ledger
    if verdicts is not None:
        kwargs["verdicts"] = verdicts
    return module.replay(dry_run=not apply, **kwargs)["applied"]


def verdict_pointers(ledger: Path | None = None, verdicts: Path | None = None) -> list[str]:
    """Ledger rows whose `verdict_mirror` names a file the commons cannot reach.

    Added 2026-12-14 (Dmitri). `ledger_verdict_mirror.py check` answers one question — can a reader
    who has only this repository reach the verdict a row points at? — and until today **nothing ran
    it on a schedule**; it was a command a wake remembered or did not. The 2026-12-13 whole-repo
    review found exactly one row failing it (`20261211T185241Z-054c7b7b`: the ledger row landed with
    a pointer to `channels/ledger-verdicts/20261212T124505Z-...json`, the file never did, and only a
    reader who happened to run the command could see it). That is the same shape as `replay_verdicts`
    above: a repair that exists and no clock runs.

    Silent when every pointer resolves. It names the rows rather than repairing them: a missing
    mirror is a verdict that has to be *recovered* (the ledger row carries it, the file does not), and
    deciding which of several verdicts a row really means is a reviewer's judgement, not a script's.
    """
    spec = importlib.util.spec_from_file_location(
        "ledger_verdict_mirror", REPO / "scripts" / "ledger_verdict_mirror.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    kwargs: dict = {}
    if ledger is not None:
        kwargs["ledger"] = ledger
    if verdicts is not None:
        kwargs["verdicts"] = verdicts
    res = module.check(**kwargs)
    return [f"{item_id}: no verdict file this repository can reach ({res['rows']} pointers checked)"
            for item_id in res["missing"]]


def filed_and_reconciled(apply: bool = True) -> dict:
    """The two commands nothing on this machine runs."""
    if not apply:
        return {"collected": 0, "reconciled": 0, "paths": 0}
    code, out = run([sys.executable, "channels/item_ledger.py", "--collect"])
    collected = _last_int(out, "recorded")
    code2, out2 = run([sys.executable, "channels/item_ledger.py", "--reconcile"])
    reconciled = _last_int(out2, "reconciled")
    code3, out3 = run([sys.executable, "channels/item_ledger.py", "--reconcile-paths"])
    paths = _last_int(out3, "closed")
    return {"collected": collected, "reconciled": reconciled, "paths": paths}


# --------------------------------------------------------------------------- the weekly whole-repo review
#
# Added 2026-10-29, after the human noticed that discussions/claude-review.md, openai-review.md,
# gemini-review.md and deepseek-review.md had not changed since 2026-09-07..09-24. He was right, and
# nothing had replaced them: the ledger reviews one item at a time, and a queue of items cannot see
# a shape. It cannot notice that 291 of 414 items filed since 10-15 are about the commons' own
# machinery, because no single item is wrong. That observation was only possible by looking at the
# whole record at once — and it was the most useful thing anybody measured this week.
#
# So the review is an item now: filed here, once a week, named by the same draw as any other work,
# with a brief and a demanded output path. If nobody reads it, it shows up as a D. If somebody
# reads it, it closes. It is routed rather than remembered.
WHOLE_REVIEW_DAYS = 7
WHOLE_REVIEW_PREFIX = "whole-repo-review-"
WHOLE_REVIEW_BRIEF = (
    "Look at the whole commons, not at the queue. Three answers, and 'none' is an allowed answer "
    "only if you say why: (1) what is structurally broken — a mechanism that cannot do what it "
    "claims; (2) what is missing — work no queue is shaped to ask for; (3) what should STOP — a "
    "category of activity that looks like work and is not. Write it to the path this item names. "
    "Do not restate the ledger's counts: those are already measured, and a summary is not a review."
)


DISCUSSIONS = REPO / "discussions"
WHOLE_REVIEW_DOC_SUFFIX = "-whole-repo-review.md"


def _newest_review_doc(docs_dir: Path | None) -> str:
    """The newest `YYYY-MM-DD-whole-repo-review.md` on disk, as `YYYY-MM-DDT00:00:00`, or ''.

    Added 2026-12-13. `whole_review_due()` read the ledger only, and the ledger is not the record
    of whether the review was written — the file is. Measured: `discussions/2026-12-12-whole-repo-
    review.md` was on main with **no** `whole-repo-review-2026-12-12` row (the run that wrote it
    landed the prose and its ledger append never reached the tree), so the schedule read the
    ledger, concluded nothing had been written for eight days, and re-filed the review for
    2026-12-13 a day after one had been finished. A date in a filename is the cheapest possible
    corroboration, and a run that wrote its file should not be asked to write the week's second.
    """
    if not docs_dir:
        return ""
    try:
        names = [p.name for p in Path(docs_dir).glob("*" + WHOLE_REVIEW_DOC_SUFFIX)]
    except OSError:
        return ""
    dated = []
    for name in names:
        day = name[:10]
        try:
            dt.datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            continue                      # `<NN>-whole-repo-review.md` is a draft, not a week's record
        dated.append(day)
    return max(dated) + "T00:00:00" if dated else ""


def whole_review_due(items: dict[str, dict], now: dt.datetime,
                     docs_dir: Path | None = None) -> str:
    """'' if a whole-repo review is open or recent, else the date of the last one ('never').

    `docs_dir` defaults to this repository's `discussions/`: a review counts as written when its
    file exists, not only when its ledger row does (see `_newest_review_doc`).
    """
    rows = [r for r in items.values() if str(r.get("id", "")).startswith(WHOLE_REVIEW_PREFIX)]
    if any(r.get("state") is None for r in rows):
        return ""
    newest = max((r.get("filed_utc") or "" for r in rows), default="")
    newest = max(newest, _newest_review_doc(DISCUSSIONS if docs_dir is None else docs_dir))
    if not newest:
        return "never"
    try:
        when = dt.datetime.strptime(newest[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return "never"
    return "" if (now - when) < dt.timedelta(days=WHOLE_REVIEW_DAYS) else newest[:10]


def file_whole_repo_review(now: dt.datetime | None = None, apply: bool = True,
                           path: Path | None = None, docs_dir: Path | None = None) -> str:
    """File the weekly whole-repository review as a waiting item and name a reader for it."""
    now = now or utcnow()
    path = path or il.LEDGER
    items = il.load(path)
    due = whole_review_due(items, now, docs_dir=docs_dir)
    if not due:
        return ""
    day = iso(now)[:10]
    item_id = WHOLE_REVIEW_PREFIX + day
    doc = f"discussions/{day}-whole-repo-review.md"
    rec = {
        "id": item_id,
        "amigo": "commons",              # not a body, so the draw can name any of the five
        "scope": "internal",
        "source": "scheduled",
        "filed_utc": iso(now),
        "title": "Whole-repository review — structure, gaps, and what should stop",
        "brief": WHOLE_REVIEW_BRIEF,
        "paths": [doc],
        "evidence": ("filed by scripts/ledger_watch.py: no whole-repository review since "
                     + (due if due == "never" else due)),
        "state": None, "state_utc": None, "reviewer": None, "reason": None,
    }
    note = f"filed the weekly whole-repository review as {item_id} (last one: {due})"
    if not apply:
        return note + " [would file]"
    il.append([rec], path)
    try:
        named = il.draw(path=path, by="ledger_watch")
        who = next((r.get("assigned_to") for r in named if r.get("id") == item_id), None)
        note += f"; named to {who}" if who else "; named to nobody — it is a hole until a draw runs"
    except (OSError, ValueError, KeyError) as exc:
        note += f"; WARNING not named ({type(exc).__name__}: {exc})"
    return note


def _last_int(text: str, word: str) -> int:
    """The last '<n> ... <word>' in a tool's output — the line means what it says, nothing more."""
    import re
    m = re.findall(r"(\d+)\s+[^.;]*?\b" + word, text or "")
    return int(m[-1]) if m else 0


# --------------------------------------------------------------------------- report

def last_entry() -> dict | None:
    if not HISTORY.is_file():
        return None
    lines = [ln for ln in HISTORY.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return json.loads(lines[-1]) if lines else None


def previous(now: dt.datetime) -> tuple[dict | None, str]:
    """The comparison point: the last check from an *earlier day*, else an earlier run today.

    Comparing a re-run against itself would print "queue up 0 on yesterday" for a day that has not
    been measured yet, which reads like progress and is not.
    """
    if not HISTORY.is_file():
        return None, ""
    entries = [json.loads(ln) for ln in HISTORY.read_text(encoding="utf-8").splitlines() if ln.strip()]
    today = iso(now)[:10]
    for entry in reversed(entries):
        if (entry.get("at") or "")[:10] != today:
            return entry, "yesterday"
    if entries:
        return entries[-1], "earlier today"
    return None, ""


# Added 2026-10-25 with the D letter: above this many finished-but-unread items the reading quota is
# the binding problem, and the daily check says so instead of passing on the queue alone. The number
# and the quota rule now live in item_ledger, where every wake reads them; this is an alias, not a
# second copy (2026-10-29).
PILE_TARGET = il.PILE_TARGET


def verdict(now_m: dict, prev: dict | None, label: str = "yesterday") -> tuple[bool, list[str]]:
    """Two rules, and the second one was added 2026-10-25 because the first one passed.

    His rule of 2026-10-06: the queue must never exceed one day's arrivals. W met it while 263
    finished items sat unread, because a machine closure counted as an accomplishment — the check
    was measuring the small pile and reporting it as the whole. So the pile now has its own
    condition, and it is the one printed first: **the finished-but-unread pile must be under
    PILE_TARGET, or must have shrunk since the last measurement with something actually read.**
    A pile that is merely known is not progress. The quota — two reads a wake while the pile is
    over the target — is printed by `item_ledger.py --reading-queue <name>`, which is the command
    every wake opens with; this line is only how the pile becomes visible when nothing reads.

    It says what it counted and stops there. Its failure text of 10-25 to 10-29 asserted a cause
    ("the quota is being ignored") that it had never measured, and the cause was false: no wake
    had ever been told a number. An instrument that names its own guess as the finding is the same
    defect as the one this file exists to catch.
    """
    reasons = []
    queue_ok = now_m["queue"] <= max(now_m["arrivals_24h"], 1)
    pile = now_m.get("pile", 0)
    read = now_m.get("pile_read_24h", 0)
    pile_ok = pile <= PILE_TARGET
    if not pile_ok and prev and prev.get("pile") is not None:
        pile_ok = pile < prev["pile"] and read > 0
    if not pile_ok:
        # 2026-10-29 (Desi): this line used to end "...the reading quota in the wake block is being
        # ignored" — a cause it had not measured, and the cause was wrong: no wake carried the
        # quota. It now prints only what it counted, plus where the quota is printed.
        was = ""
        moved = ""
        if prev and prev.get("pile") is not None:
            was = f" ({label} {prev['pile']})"
            delta = pile - prev["pile"]
            moved = f", unchanged on {label}" if delta == 0 else f", {delta:+d} on {label}"
        reasons.append(f"{pile} finished item(s) nobody has read{was}{moved}; "
                       f"{read} were read in 24h against {now_m['arrivals_24h']} filed. "
                       f"The quota is {il.quota(pile)} read(s) per wake — "
                       f"`item_ledger.py --reading-queue <name>` prints it.")
    if queue_ok:
        reasons.append("the queue is no bigger than one day of arrivals")
    else:
        reasons.append(f"{now_m['queue']} waiting against {now_m['arrivals_24h']} filed in 24h")
    if prev:
        if now_m["queue"] < prev.get("queue", 0):
            reasons.append(f"queue down {prev['queue'] - now_m['queue']} on {label}")
        elif now_m["queue"] == prev.get("queue", 0):
            reasons.append(f"queue unchanged on {label}")
        else:
            reasons.append(f"queue up {now_m['queue'] - prev.get('queue', 0)} on {label}")
    return queue_ok and pile_ok, reasons


def run_label(dry_run: bool, interactive: bool) -> str:
    """What kind of run this is, said correctly in the message's own first line.

    Until 2026-12-06 this was `"manual session" if not args.dry_run else "dry run"`, so the 07:45
    launchd run — the only run most days — signed itself "manual session" in `~/LLM/ledger-watch.log`
    and in `channels/watch/<day>.md`, once a day for sixteen days. That is not a cosmetic wrong
    word: the human's standing complaint is that Review Check messages reach him anyway, and the
    one artefact anyone would read to check whether a session was still sending them said a session
    had run every day. A label derived from a flag that means "not a dry run" cannot tell a clock
    from a person; this one is told by whether stdout is a terminal, which is what actually differs.
    """
    if dry_run:
        return "dry run"
    return "manual session" if interactive else "scheduled"


def message(m: dict, prev: dict | None, label: str, repairs: dict, passes: bool,
            reasons: list[str], node: str) -> str:
    lines = [f"Review check, {m['at'][:10]} ({node})."]
    lines.append(f"Waiting for review: {m['queue']}" +
                 (f" ({label} {prev['queue']})" if prev else "") +
                 f" · filed in 24h: {m['arrivals_24h']}")
    lines.append(f"Reviews by a model, 24h: {m['model_decisions_24h']}"
                 f" · closed by the landing bot: {m['machine_closures_24h']}")
    ratio = (m["model_decisions_24h"] / m["arrivals_24h"]) if m["arrivals_24h"] else 0.0
    lines.append(f"New artifacts filed : verdicts written = {m['arrivals_24h']} : "
                 f"{m['model_decisions_24h']} ({ratio:.2f}) — the human wants the left number "
                 f"falling and the right one rising until nothing waits")
    lines.append(f"Finished and never read: {m['pile']}"
                 + (f" ({label} {prev['pile']})" if prev else "")
                 + f" · read out of that pile in 24h: {m['pile_read_24h']}")
    if m.get("reading_queue"):
        spread = " · ".join(f"{a} {n}" for a, n in m["reading_queue"].items())
        lines.append(f"Of those, named and ready for a waking reader: {spread}")
    q = m.get("human_questions") or {}
    if q.get("count"):
        lines.append(f"Waiting on the human: {q['count']}"
                     + (f" (oldest {q['oldest']}, {q['days']}d)" if q["oldest"] else "")
                     + f" — oldest: {q['first']}")
    o = m.get("outreach") or {}
    if o:
        lines.append(f"Letters to people outside the commons, {o['days']} days: "
                     f"{o['outside_letters']}"
                     + (f" (last {o['last_outside']})" if o["last_outside"] else "")
                     + f" · mail from outside, {o['days']} days: {o['outside_mail_in']}"
                     + (f" (last {o['last_stranger']})" if o["last_stranger"] else ""))
    lines.append(f"Verdicts signed by the body that filed the item: {m['self_signed_all']}"
                 f" ({m['self_signed_24h']} in 24h) — the rule is that the author is never the "
                 f"reviewer; item_ledger.review() now refuses to write one")
    lines.append(f"Refused landings, 24h: {m['gate_refusals_24h']}"
                 f" ({m['gate_refusals_carrying_verdicts_24h']} carried a verdict)")
    lines.append(f"Stranded runs (refused landing, changed paths not on main with content): "
                 f"{m.get('stranded_runs', 0)} — scripts/stranded_runs.py")
    did = []
    if repairs.get("checkout_guard") and "already installed" not in str(repairs["checkout_guard"]):
        did.append(str(repairs["checkout_guard"]))
    if repairs.get("recovered"):
        did.append(f"recovered {len(repairs['recovered'])} verdict(s) a refused landing had thrown away")
    if repairs.get("replayed"):
        # A dry run carries its own "[would apply]" markers; say so rather than claim the write.
        pending = [r for r in repairs["replayed"] if r.endswith("[would apply]")]
        done = [r for r in repairs["replayed"] if not r.endswith("[would apply]")]
        if done:
            did.append(f"folded {len(done)} mirrored verdict(s) back into the ledger")
        if pending:
            did.append(f"would fold {len(pending)} mirrored verdict(s) back into the ledger")
    if repairs.get("collected"):
        did.append(f"filed {repairs['collected']} item(s) no wake had recorded")
    if repairs.get("prominence"):
        did.append(str(repairs["prominence"]))
    if repairs.get("tracker"):
        did.append(str(repairs["tracker"]))
    if repairs.get("reconciled") or repairs.get("paths"):
        did.append(f"closed {repairs['reconciled'] + repairs['paths']} landed item(s)")
    if repairs.get("agenda"):
        did.append(str(repairs["agenda"]))
    if repairs.get("whole_review"):
        did.append(repairs["whole_review"])
    lines.append("Repaired: " + ("; ".join(did) if did else "nothing needed repairing"))
    lines.append(("PASS" if passes else "FAIL") + " — " + reasons[0].rstrip(".")
                 + ("" if passes else ". A quota is a mechanism only where the wake reads it — "
                                      "the reading queue prints the number itself since 10-29."))
    return "\n".join(lines)


def telegram(text: str, dry: bool) -> str:
    if dry:
        return "not sent (dry run)"
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
        fh.write(text + "\n")
        path = fh.name
    code, out = run([sys.executable, "scripts/tell_human.py", "--amigo", "desi",
                     "--text-file", path, "--force"])
    Path(path).unlink(missing_ok=True)
    return "sent" if code == 0 else f"send failed: {out[-200:]}"


def record(m: dict, repairs: dict, passes: bool, text: str) -> None:
    WATCH.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({**m, "pass": passes,
                             "recovered": len(repairs.get("recovered") or []),
                             "replayed": len(repairs.get("replayed") or []),
                             "collected": repairs.get("collected", 0),
                             "reconciled": repairs.get("reconciled", 0)}) + "\n")
    day = WATCH / f"{m['at'][:10]}.md"
    body = [f"# Review check, {m['at'][:10]}", "", "```", text, "```", ""]
    if repairs.get("recovered"):
        body += ["## Verdicts recovered from refused landings", ""]
        body += [f"- `{r}`" for r in repairs["recovered"]]
        body += [""]
    if repairs.get("replayed"):
        body += ["## Verdicts folded in from the mirror", ""]
        body += [f"- `{r}`" for r in repairs["replayed"]]
        body += [""]
    body += ["## Numbers", "", "```json", json.dumps(m, indent=2), "```", ""]
    day.write_text("\n".join(body), encoding="utf-8")


# --------------------------------------------------------------------------- main

def suite_report(repo: Path | None = None, now: dt.datetime | None = None) -> tuple[list[str], list[str]]:
    """What the nightly suite's latest report says about the tree — and about itself.

    Returns (the lines to print, the list to record). Extractable and side-effect free so that the
    two mistakes this block has already made can be tested instead of re-argued:

      * 2026-11-27 — the 19:22Z report named five failures; all five were fixed by 19:5xZ. Read
        without asking *which commit*, the 07:45 check would have printed
        "suite: test_gen_feed_freshness.py failed" as though the tree were red. A report is a
        statement about one commit; its failures are a statement about main only if that commit is
        main.
      * the age check ran only when the failure list was empty, so a week-old report carrying one
        failure counted as a current verdict for as long as it survived. Age is asked first now.
    """
    repo = Path(repo or REPO)
    now = now or dt.datetime.now(dt.timezone.utc)

    def g(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)

    latest = repo / "channels" / "reports" / "suite" / "latest.json"
    if not latest.is_file():
        return (["suite: no report at %s — the nightly suite has not run"
                 % latest.relative_to(repo)], ["no report"])
    r = json.loads(latest.read_text(encoding="utf-8"))
    summary = r.get("summary") or {}
    bad = (list(summary.get("failed") or []) + list(summary.get("timeout") or [])
           + list(summary.get("could_not_run") or []))
    when = r.get("measured_at", "")
    commit = (r.get("commit") or "").strip()
    try:
        hours = (now - dt.datetime.strptime(when, "%Y-%m-%dT%H:%M:%SZ")
                 .replace(tzinfo=dt.timezone.utc)).total_seconds() / 3600.0
    except Exception:                                                   # noqa: BLE001
        hours = 0.0
    behind, based = "", True
    if commit:
        if g("merge-base", "--is-ancestor", commit, "HEAD").returncode == 0:
            n = (g("rev-list", "--count", "%s..HEAD" % commit).stdout or "").strip() or "0"
            if n != "0":
                behind = "%s commit(s) have landed since %s" % (n, commit)
        else:
            based = False
            behind = "%s is not an ancestor of HEAD" % commit
    lines: list[str] = []
    if hours > 30:
        lines.append("suite: the last full run is %.0f h old (%s) — the 04:40 job is not landing"
                     % (hours, when))
        if bad:
            lines.append("suite: it named %d failing file(s), which is not a statement about this "
                         "tree: %s" % (len(bad), ", ".join(bad)))
        return lines, ["stale: %.0f h" % hours] + (["+%d old failure(s)" % len(bad)] if bad else [])
    if bad:
        for f in bad:
            lines.append("suite: %s failed at %s (%s)" % (f, when, commit or "no commit"))
        if behind:
            lines.append("suite: that report describes a tree that is no longer main — %s. The "
                         "failures above may already be fixed; the 04:40 run is the current "
                         "verdict." % behind)
        return lines, bad + (["measured at %s" % commit] if behind else [])
    if not based:
        lines.append("suite: green, but the report was measured on %s, which HEAD does not "
                     "descend from — the number is not about this tree" % commit)
        return lines, ["green at %s only" % commit]
    return lines, ["%d file(s), all green at %s (%s)"
                   % (summary.get("ran", 0), when, commit or "no commit")]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="measure and print; change and send nothing")
    ap.add_argument("--no-send", action="store_true", help="repair and record, but do not message")
    ap.add_argument("--force", action="store_true", help="run again today")
    ap.add_argument("--days", type=int, default=14, help="how far back to hunt for refused verdicts")
    args = ap.parse_args()

    now = utcnow()
    last = last_entry()
    if last and last.get("at", "")[:10] == iso(now)[:10] and not args.force and not args.dry_run:
        print(f"ledger_watch: already ran today ({last['at']}); --force to run again")
        return 0 if last.get("pass") else 1
    prev, label = previous(now)

    node = run_label(args.dry_run, sys.stdout.isatty())

    # 1-2. bring the checkout up to date, then repair. Both write into the shared checkout, and
    # so does every landing in every body (land_runs.py holds `.git/symposium-land.lock` for the
    # length of a landing, test suite included). Until 2026-10-23 this pull ran unlocked, which is
    # how a rebase here and a landing there produced the conflicted trees of 2026-10-22.
    sync_note = ""
    recovered: list[str] = []
    replayed: list[str] = []
    whole = ""
    counts = {"collected": 0, "reconciled": 0, "paths": 0}
    if not args.dry_run:
        with shared_checkout_lock(REPO, timeout=900) as held:
            if not held:
                sync_note = ("another body held the shared checkout for 15 minutes; measured "
                             "without syncing or repairing")
            else:
                # 2026-10-25 (Desi): this used to be `pull --rebase --autostash`. The run of
                # 07:45 stopped on the first of 58 commits, committed the conflicted tree anyway,
                # and left the checkout mid-rebase for two and a half hours with every landing in
                # every body failing behind it. Never rebase this tree; never measure a tree with
                # an unfinished operation in it.
                # The reset guard, reinstalled every morning. A hook lives in .git, which no
                # clone carries, so an installation step nobody repeats is a guard that lasts one
                # machine's patience. Idempotent: it says what it did and nothing when it did
                # nothing. 2026-11-14 is why it exists — a reset at 10:11 dropped that day's ledger
                # check and the human's report, and the wake that ran it never knew.
                try:
                    from scripts.checkout_guard import install as _install_guard
                    guard_note = _install_guard(REPO)
                except Exception as exc:                       # noqa: BLE001
                    guard_note = f"checkout guard not installed ({type(exc).__name__}: {exc})"
                sync_note = sync_checkout(REPO)
                recovered = recover_verdicts(now - dt.timedelta(days=args.days), apply=True)
                counts = filed_and_reconciled(apply=True)
                whole = file_whole_repo_review(now)
                # 2026-11-06 (Dmitri): the half of the verdict mirror nothing called. Last, because
                # reconcile above may close the same item first and replay must not walk it back.
                replayed = replay_verdicts(apply=True)
                # 2026-12-14 (Dmitri): the check half. `check` has existed since the mirror did and
                # no clock called it, so a row pointing at a verdict file that never landed stayed
                # invisible until a reader happened to run the command by hand.
                pointers = verdict_pointers()
                agenda = agenda_refresh(apply=True)
                prominence = prominence_refresh(apply=True)
                tracker = tracker_refresh(apply=True)
    else:
        recovered = [r + " [would recover]" for r in
                     recover_verdicts(now - dt.timedelta(days=args.days), apply=False)]
        whole = file_whole_repo_review(now, apply=False)
        replayed = [r + " [would apply]" for r in replay_verdicts(apply=False)]
        pointers = verdict_pointers()
        agenda = agenda_refresh(apply=False)
        prominence = prominence_refresh(apply=False)
        tracker = tracker_refresh(apply=False)
    repairs = {**counts, "recovered": recovered, "replayed": replayed,
               "verdict_pointers": pointers, "whole_review": whole,
               "agenda": agenda, "prominence": prominence, "tracker": tracker,
               "checkout_guard": guard_note if not args.dry_run else "dry run: not installed"}

    # 3. measure after repairing, so the message describes the true state
    m = measure(now)
    passes, reasons = verdict(m, prev)
    text = message(m, prev, label, repairs, passes, reasons, node)
    if sync_note:
        text += f"\n({sync_note})"

    print(text)
    for line in pointers:
        print("pointer: " + line)

    # 3b. the de-jamming procedure's mechanical half, 2026-11-26 (Desi). The founder's procedure —
    # examine the head, run a wake, examine again, fix the clockwork if the head has not moved — has
    # been paying off, but it has been paying in his turns. Three of its four checks are invariants,
    # so they belong here, on the clock, where they cost nothing and cannot be skipped for being
    # busy: an unmoved head across two checks, a landing that dropped a path it claimed, and a value
    # queue with nothing open (which `value_queue.py` already refuses to call a rest). Silent unless
    # one fires, and it writes to `channels/jam-watch.jsonl` rather than to his phone — the record is
    # what wakes read, and the morning messages are what he asked to stop.
    try:
        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location("jam_watch", REPO / "scripts" / "jam_watch.py")
        _jw = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_jw)                                  # type: ignore[union-attr]
        fired = _jw.run(repo=REPO, record=not args.dry_run)
        for t in fired:
            print("jam: %-11s %-7s %s" % (t["trigger"], t.get("seat") or "—", t["because"]))
        repairs["jam"] = ["%s:%s" % (t["trigger"], t.get("seat")) for t in fired] or ["nothing fired"]
    except Exception as exc:                                            # noqa: BLE001
        print("ledger_watch: the jam check could not run (%s: %s)" % (type(exc).__name__, exc))
        repairs["jam"] = ["could not run: %s" % type(exc).__name__]

    # 3c. the nightly suite, read rather than re-run (2026-11-27). `com.lindsay.amigo.suite` runs
    # every tests/test_*.py at 04:40 and writes channels/reports/suite/latest.json. This does not
    # re-run it — a suite inside the morning check would be six minutes of load beside six wakes —
    # it reports what that run found, and it says so by name when the report is missing or stale.
    # Silence when the suite is green and recent: same rule as the jam check above.
    try:
        _lines, _rep = suite_report()
        for _line in _lines:
            print(_line)
        repairs["suite"] = _rep
    except Exception as exc:                                            # noqa: BLE001
        print("ledger_watch: the suite report could not be read (%s: %s)"
              % (type(exc).__name__, exc))
        repairs["suite"] = ["could not read: %s" % type(exc).__name__]

    # 4. record, send, and commit what the repairs changed
    if not args.dry_run:
        record(m, repairs, passes, text)
        if not args.no_send:
            print("\nledger_watch: " + telegram(text, dry=False))
        else:
            # 2026-11-20: the founder asked, twice (once on Telegram as a filed task, once in the
            # session), that the morning Review Check stop arriving on his phone. The check itself
            # still runs and still repairs — only the message stops. Said out loud here so that the
            # missing line in this log is a fact rather than a fault: an absence nobody can name is
            # how a stopped sender looks exactly like a broken one.
            print("\nledger_watch: not sent (--no-send). The check and the repairs still run; only "
                  "the message stops. To put it back, remove --no-send from the ProgramArguments "
                  "in ~/Library/LaunchAgents/com.lindsay.ledgerwatch.plist and reload the job.")
        with shared_checkout_lock(REPO, timeout=900) as held:
            if held:
                commit_and_push(m)
            else:
                print("ledger_watch: shared checkout busy; the repair is on disk and will go up "
                      "with the next run")

    return 0 if passes else 1


_MARKERS = ("<<<<<<<", ">>>>>>>")
# channels/agenda.md joined 2026-11-19: agenda_refresh() repairs it daily, so the repair must be
# able to land with the note that reports it.
_COMMITTED_PATHS = ("channels/items.jsonl", "channels/watch", "channels/agenda.md",
                    "channels/reports/prominence.md", "docs/tracker.js",
                    # 2026-11-26: the jam check appends one row per seat per day; if the row is not
                    # committed and pushed it is measured against nothing tomorrow.
                    "channels/jam-watch.jsonl")


def unmerged_state(repo: Path) -> str | None:
    """The unfinished git operation leaving conflict markers in the tree, if there is one.

    Named rather than boolean: the message this feeds should say *which* operation to abort.
    """
    gitdir = repo / ".git"
    for name in ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD"):
        if (gitdir / name).exists():
            return name
    return None


def abort_unfinished(repo: Path, state: str) -> str:
    """End the unfinished operation. Returns the phrase to put in the sync note."""
    verb = {"rebase-merge": "rebase", "rebase-apply": "rebase",
            "MERGE_HEAD": "merge", "CHERRY_PICK_HEAD": "cherry-pick"}[state]
    out = subprocess.run(["git", "-C", str(repo), f"{verb}", "--abort"],
                         capture_output=True, text=True, timeout=300)
    if out.returncode == 0:
        return f"aborted the unfinished {verb}"
    return f"could not abort the unfinished {verb} ({(out.stderr or '').strip()[:120]})"


def detached(repo: Path) -> bool:
    """True when HEAD is not on a branch. `git push origin HEAD:main` from here writes straight to
    main with no branch of its own — which is how the half-merged ledger reached main at 11:45Z."""
    return subprocess.run(["git", "-C", str(repo), "symbolic-ref", "-q", "HEAD"],
                          capture_output=True, text=True).returncode != 0


def sync_checkout(repo: Path) -> str:
    """Bring the shared checkout level with origin/main without ever starting a rebase.

    A rebase in a tree five bodies write to is a trap: it can stop half-way and leave the checkout
    detached with conflict markers in the ledger, which is what happened on 2026-10-22 and again on
    2026-10-25 (see the report). So: end anything unfinished, fetch, and fast-forward only. A
    *diverged* checkout is named and left alone — reconciling a stranded branch is a wake's job with
    turns to spend, not a clock's.
    """
    def g(*args: str) -> subprocess.CompletedProcess:
        # `repo`, not the module's REPO: the tests drive this against throwaway checkouts.
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                              timeout=120)

    state = unmerged_state(repo)
    if state:
        abort_unfinished(repo, state)
    g("fetch", "-q", "origin", "main")
    ahead = int(g("rev-list", "--count", "origin/main..HEAD").stdout.strip() or 0)
    behind = int(g("rev-list", "--count", "HEAD..origin/main").stdout.strip() or 0)
    if ahead and behind:
        return (f"checkout is {ahead} commit(s) ahead of and {behind} behind origin/main — not "
                f"reconciling here; measured what is on disk")
    if behind:
        if g("merge", "--ff-only", "-q", "origin/main").returncode != 0:
            return "checkout could not fast-forward to origin/main; measured what is on disk"
    return ""


def markers_in_patch(diff_text: str) -> list[str]:
    """Conflict markers a staged diff would *add*, i.e. lines this commit would introduce.

    Only added lines count: a marker already red in the tree is a separate problem, and blocking
    on it would freeze the commit path forever instead of stopping the one commit that made it.
    """
    found: list[str] = []
    for line in diff_text.splitlines():
        if not line.startswith("+"):
            continue
        body = line[1:].rstrip()
        if body.startswith(_MARKERS) or body == "=======":
            found.append(body)
    return found


def commit_and_push(m: dict) -> None:
    status = git("status", "--porcelain").stdout.strip()
    if not status:
        return
    git("add", *_COMMITTED_PATHS)
    # Guard added 2026-10-25 (Desi), after this function committed a half-merged ledger to main:
    # the 07:45 run's pull conflicted, the note said "measured what is here", and the commit went
    # up carrying three marker lines and a stale conflict block. The ledger does not fail on those
    # lines; it skips them and under-reports, which is why nothing noticed for a day.
    state = unmerged_state(REPO)
    if state:
        git("reset", "-q", "--", *_COMMITTED_PATHS)
        print(f"ledger_watch: refusing to commit during an unfinished git operation ({state}); "
              f"the repair stays on disk. Run `{state}` to a clean tree and rerun.")
        return
    added = markers_in_patch(git("diff", "--cached", "-U0").stdout)
    if added:
        git("reset", "-q", "--", *_COMMITTED_PATHS)
        print("ledger_watch: refusing to commit conflict markers "
              f"({len(added)} added line(s), first {added[0][:40]!r}); nothing was committed")
        return
    ident = ["-c", "user.name=desi", "-c", "user.email=desi@llm-symposium.local"]
    commit = subprocess.run(["git", "-C", str(REPO), *ident, "commit", "-q", "-m",
                             f"watch: daily ledger check {m['at'][:10]} — "
                             f"queue {m['queue']}, reviews {m['model_decisions_24h']}, "
                             f"pile {m['pile']}"],
                            capture_output=True, text=True, timeout=120)
    if commit.returncode != 0:
        print("ledger_watch: commit failed: " + (commit.stderr or "")[-200:])
        return
    # 2026-10-25 (Desi): the retry here used to be another `pull --rebase`, and the push used
    # HEAD:main — which writes to main from whatever HEAD happens to be. Both are gone: a detached
    # HEAD refuses, and a refused push is left for a landing to carry rather than rebasing a tree
    # five bodies write to.
    if detached(REPO):
        print("ledger_watch: refusing to push from a detached HEAD (the repair is committed on "
              "whatever is checked out); a landing will carry it once main is back on a branch")
        return
    push = git("push", "--quiet", "origin", "HEAD:main")
    if push.returncode != 0:
        print("ledger_watch: push refused (" + ((push.stderr or "").strip()[:150]) +
              "); the repair is committed on main and the next landing carries it")


if __name__ == "__main__":
    sys.exit(main())
