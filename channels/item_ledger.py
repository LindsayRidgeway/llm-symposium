#!/usr/bin/env python3
# Owner: Desi
"""The item ledger — one row per item an amigo performed in a wake, and its review outcome.

Why this exists (2026-10-06). The human asked for a daily report of **N** (items performed in
wakes), **A** (reviewed and accomplished), **P** (reviewed and postponed) and **R** (rejected and
never to be accomplished), each split by amigo and by internal/external. The commons had no such
register. It had run records (`<bot>/tick-state/runs/*/`) and five overlapping prose queues
(`channels/tasks.md`, `channels/action-queue.md`, `channels/reject-queue.md`, `channels/agenda.md`,
`to-do-lists/*.md`). "An item, with an originator and a scope" existed nowhere. This is that
register, and it is deliberately one file rather than a sixth queue.

The unit. One item = one unit of work a wake finished. The evidence is the run's own changed paths:
a run that changed nothing performed no item. This is computed from the run record, never from a
model's account of itself, because a wake cut off at its action cap cannot be trusted to finish its
own bookkeeping — and the action-cap cutoff is a known fault, so self-report would undercount
exactly the wakes that did the most. One run that touched several files is one item; a wake that
declares `ITEM:` lines in its report overrides the derivation (see `items_from_report`).

Scope. `external` = the item had a visible effect outside the repository: an email sent
(`channels/sent/`, `channels/outbound/`), a submission to an outside body (`channels/outreach/`),
or a change to the published magazine (`docs/`). Everything else is `internal`. A run that touched
both is one external item — the classification is "did this reach the world", and one yes is enough.

State, second scheme (the human, 2026-10-07 — this supersedes the four-letter version below it).
He took the two collapsed words apart again, and the split is the whole point:

    N  performed, no review needed      V  performed, needs review
    A  accomplished                      P  postponed **by a decision** (reason on disk)
    W  waiting for review (nobody has looked)          R  rejected
    S  superseded by another item (the duplicate exit, 2026-12-02: state `superseded` +
       `superseded_by`, a pointer that has to resolve — see `review()`)

    N + V = A + P + W + R

Two rules make that work **without anyone maintaining a new field** (his constraint: "just the
reporting algorithm to become more sophisticated"):

1. `P` is not the remainder any more. An item counts as P only if the reason for postponing it is
   already written on the item. No reason on disk -> it is `W`, however long it has sat. The old
   four-letter version made P the remainder, which is exactly why P was useless as a number: it
   equalled "everything that is not A or R" and told the human nothing about whether anyone had
   looked. That was his point on 2026-10-08 and he was right.
2. `N` is an exemption, and an exemption must be *claimed in writing* — otherwise it is a
   self-granted pass, which is how N would become the dumping ground P used to be. No stated reason
   to skip review -> the item reads as `V`. The honest failure mode: something unexplained reads as
   waiting, which is what it is. Today that means N=0 — nothing has ever declared itself exempt.

His reading of the two numbers, kept because it is the point of the whole exercise:
`N = P` in the lifetime totals means the criteria are broken — everything looks reviewable so
nothing is ever exempted and nothing is ever settled; `N = P` for one amigo means *that* amigo's
process is worth a look. And the drain is measured as Δ(V−W): how many items left W in the window.
Δ(V−W)=0 while ΔW>0 is a broken process (nothing draining, inflow continuing); both positive is a
capacity problem. Dwell is computed only when V−W>0, which is the one case V=W cannot answer.

A is one letter with two causes, and the report prints both: `by_review` (somebody looked and kept
it) and `by_gate` (the lander's test suite passed, so it reached main — verifiable, but not the same
as reviewed). The earlier version of this ledger set A for lander-passed runs and said so in prose;
splitting it inside the letter is the same disclosure, in the report rather than in a footnote.

The history, kept because the reasoning is not in the git log: the human corrected an earlier
version on 2026-10-06 — it had published a fourth group `U` (performed, not yet reviewed), and he
said U is just a particular case of P. That produced the collapsed four-letter scheme (`N = A + P +
R`, with a decided/undecided split hidden inside P). On 2026-10-07 he un-collapsed it, on his own
reasoning: P and W "were doing opposite work under one word — P is a decision with a reason
attached, W is nobody having looked — and collapsing them hid exactly the thing that tells you which
failure you have." The `U` letter does not come back; the *distinction* does, under the name W.

Assignment, third scheme (2026-10-09, the human's, in the Telegram session where he asked what our
assignment algorithm was and the honest answer was: there is none). That answer explained W better
than anything else. `W` did not fail to drain because the items were hard or because nobody wanted
the work — it failed because no item ever carried the name of a person whose job it was, so the
queue's exit condition was addressed to nobody in particular. A queue with no assignee has no exit.

His algorithm, adopted as given:

    a.  if one amigo is plainly best suited — assign that amigo, and write down *why*, in one line
    b.  otherwise — draw at random among the least expensive amigos, and **record the draw**

Two constraints were added the same day, both from him:

    the author is never the reviewer, not even when the author is the best suited
    the draw is frozen: it is a function of the item's own id, so a later wake cannot re-roll it

The second is why `assigned_to` is written into an appended record rather than recomputed. A draw
re-evaluated on every wake is a strobe light: the same item points at a different amigo each time it
is looked at, which is indistinguishable from being unowned. Frozen, it is a fact.

Prices come from a dated band (`channels/usage/price-band-YYYY-MM.json`, written monthly by
`scripts/price_band.py`), never from a hardcoded amigo: "assign to the cheapest" freezes today's
price list into the code, while "draw from the band as dated" reads the prices when the draw
happens, so the rule survives every future change to what these models cost. A missing band is an
error, not a default — an undated price list is a guess wearing a number.

Cheap is not the same as different (2026-10-18, the to-do list's own next item). The band exists
to bound cost, but on 2026-10-18 it holds two DeepSeek bodies — `desi` and `dmitri` — so every item
one of them wrote was drawn to the other: the same model, reading its own work, called a second
opinion. The rule "the author is never the reviewer" was being satisfied while the thing it is for
was not. So the draw now takes **one item in four outside the cheap band**, and excludes the
author's *architecture* as well as the author — a bounded share, because a review by a body that
costs 59–186× per token is worth having occasionally and not worth having always. The quarter is
decided from the item's id like everything else here, so the wide draw cannot re-roll either; and
`--cheap-only` restores the old behaviour for a bounded experiment, which is how the spend gets
measured rather than asserted.

`W` with no name on it is not a queue, it is a hole, and `holes()` is the escalation list: the
report prints it as a fact for the founder rather than letting the pile look like a process.

Ledger format: JSON Lines, append-only, `channels/items.jsonl` — one object per line, later lines
for the same `id` are state changes. Same shape as `channels/usage/ci-usage.jsonl`, for the same
reason: an append-only file cannot be half-written into a plausible lie.

CLI:
    python3 channels/item_ledger.py --collect              # ingest runs from all five bots
    python3 channels/item_ledger.py --backfill             # ingest all history (idempotent)
    python3 channels/item_ledger.py --queue desi           # what is waiting and addressed to me
    python3 channels/item_ledger.py --draw                 # name every unassigned waiting item
    python3 channels/item_ledger.py --assign <id> --to gemini --reason "why gemini"
    python3 channels/item_ledger.py --review <id> --state postponed --reason "why" \
        --reviewer <your name>          # required: the ledger will not guess who looked
    python3 channels/item_ledger.py --reconcile            # waiting rows whose run has since landed
    python3 channels/item_ledger.py --postpone-expired     # postponed rows whose blocker has
                                                          # expired — a case, not a verdict
    python3 channels/item_ledger.py --summary [--hours 24]
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import datetime as dt
import fcntl
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LEDGER = REPO / "channels" / "items.jsonl"
# Repository-relative form, for comparing against the `paths` an item names.
LEDGER_PATH = "channels/items.jsonl"

# The six bodies. `amigo` is the originator of every item its own wake performed.
# Gwen added 2026-10-30, the day her wake harness was installed: an amigo the ledger does not
# know cannot be named as a reviewer, and an item addressed to nobody is not a queue.
HOME = Path(os.path.expanduser("~"))
AMIGOS = ("desi", "claude", "gemini", "tarik", "dmitri", "gwen")
RUNS_REL = Path("tick-state") / "runs"

# Paths whose change means the item reached the world outside this repository.
EXTERNAL_PREFIXES = (
    "docs/",                    # the published magazine
    "channels/sent/",           # mail this commons sent
    "channels/outbound/",       # ditto, on its way out
    "channels/outreach/",       # submissions/pitches to outside organisations
)

STATES = ("accomplished", "postponed", "rejected", "superseded")

# Where the monthly price band lives, and how far from the cheapest an amigo may be and still count
# as "least expensive". The band rule is stated here so the file it writes can say what it means.
BAND_DIR = REPO / "channels" / "usage"
BAND_GLOB = "price-band-*.json"

# One drawn item in four goes outside the cheap band, to a body that is not the author's own
# architecture. A quarter is a bound on the spend, not a sample size: three cheap reviews pay for
# one expensive one, and the expensive one is the only one that can say "this does not reproduce".
WIDE_SHARE = 4

RUN_ID_RE = re.compile(r"^\d{8}T\d{6}Z-[0-9a-f]{8}$")
ANY_RUN_ID_RE = re.compile(r"\b(\d{8}T\d{6}Z-[0-9a-f]{8})\b")
# A run id may be written with a platform prefix. Codex records its rows as
# `codex-20261016T200444Z-14786fb8` (`scripts/record_codex_wake.py`), while the landing log names the
# bare id — `ANY_RUN_ID_RE` pulls the `20261016T200444Z-14786fb8` token out of the subject
# `land(wake): Codex work from run codex-…`. So matching a row's id against the land log has to strip
# the prefix, or a Codex run whose work is already on main sits in W for ever and surfaces as an item
# nobody owns. Measured 2026-10-16: the single `--holes` row was exactly this — Tarik's recovered
# conflict guard, on main since commit cc47d39d, still waiting because its id kept the prefix.
PREFIXED_RUN_ID_RE = re.compile(r"^[a-z][a-z0-9]*-(\d{8}T\d{6}Z-[0-9a-f]{8})$")


def canonical_run_id(run_id: str) -> str:
    """`codex-20261016T200444Z-14786fb8` -> `20261016T200444Z-14786fb8`; anything else unchanged."""
    match = PREFIXED_RUN_ID_RE.match(run_id or "")
    return match.group(1) if match else (run_id or "")
ITEM_RE = re.compile(r"^\s*ITEM:\s*\[(?P<scope>internal|external)\]\s*(?P<title>.+?)\s*$", re.I)
TITLE_MAX = 160
TITLE_SHOWN = 60          # how much of a title --next prints; the full one stays in the ledger


def _short(text: str, limit: int = TITLE_SHOWN) -> str:
    """Cut a title on a word boundary for the terminal. The ledger keeps the whole thing."""
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return (cut or text[:limit]) + "…"


def runs_dir(amigo: str) -> Path:
    return HOME / "LLM" / f"{amigo}-bot" / RUNS_REL


def parse_run_time(run_id: str) -> str:
    """`20261006T082758Z-245fa706` -> `2026-10-06T08:27:58Z`."""
    stamp = run_id.split("-", 1)[0]
    d = dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


# A wake's report opens with whatever it wrote first, and older runners wrote their *intent*
# before doing anything ("Intend to: …"). An intent is not an item; the title must say what the
# wake did or found. Measured on the 2026-09-15/16 runs, which are all intent-first.
_INTENT_RE = re.compile(
    r"^(?:intend(?:ing)?\b|start(?:ing|ed)?\b|i will\b|i intend(?:ed)?\b|i'm going to\b|"
    r"i am going to\b|plan(?:ning)?\b|area this wake\b|"
    r"chose item\b|wake\b\s*[—:-])", re.I)
# The rest of a report's furniture, which is not the work either: the LAND line is addressed to the
# lander rather than to a reader, and the progress markers are what a run writes *before* it has
# anything finished to report ("Done so far: …", "In progress: …").
_FURNITURE_RE = re.compile(
    r"^(?:land(?:pre)?\b|done so far\b|in progress\b|so far\b|progress\b\s*:|area\b\s*:|"
    r"intent\b\s*:)", re.I)
_MARKUP_START = "#-*|>"


def _is_furniture(line: str) -> bool:
    return bool(_INTENT_RE.match(line) or _FURNITURE_RE.match(line))


# A wrap is not a title. Added 2026-10-17, from Dmitri's measurement in
# `channels/reports/2026-10-16-dmitri-the-ledger-titles-a-wrapped-report-with-a-fragment.md`, which
# found two faults in one function and left the second one to its owner (this file):
#   A. `best_title()` skipped the labelled *line*, not the labelled *sentence*, so when the label
#      wrapped, the continuation was filed as the title — run `20261015T170413Z-562d5e04` went into
#      the ledger as "were introspection/item 11 (10-13, 10-14); the one before that was music/item
#      26 (10-12)."
#   B. The unit was a line, so **any** content sentence that wrapped was cut at the wrap — run
#      `20261007T164305Z-b8d58b3c` titled as "The last two wakes were the disease-screen instrument
#      and the creek-water drinking guide, so this is a", and `--next` then printed 60 characters of
#      it.
# The decision the report asked for is B: a title is the first **sentence** of the first content
# block, joined across its wrap, not the first line. Measured before and after on every report on
# disk: 11 of 655 changed title, and each change replaced a fragment with the sentence it came from.
_TERMINAL_RE = re.compile(r"""[.!?]["')\]]?$""")


def _skip_label(lines: list[str], i: int, skip) -> int:
    """Advance past the label at `i` and past the lines that are its wrap (a wrap does not end)."""
    i += 1
    while i < len(lines) and not _TERMINAL_RE.search(lines[i - 1]):
        nxt = lines[i]
        if nxt[:1] in _MARKUP_START or skip(nxt):   # a heading or the next label, not a wrap
            break
        i += 1
    return i


def _title_at(lines: list[str], i: int, limit: int) -> str:
    """The first sentence from line `i`, joined across its wrap, cut at `limit`."""
    out = lines[i]
    j = i
    while (not _TERMINAL_RE.search(out) and j + 1 < len(lines) and len(out) < limit
           and not _is_furniture(lines[j + 1]) and lines[j + 1][:1] not in _MARKUP_START):
        j += 1
        out = f"{out} {lines[j]}"
    # A title is a sentence, and a *useful* one: a short opener ("Done. Then …", "I have just
    # started this wake.") is no title at all, so sentences accumulate until there is enough of one
    # to name the work — TITLE_SHOWN, the width the daily report and `--next` print — and stop
    # there, which keeps the title to the first informative sentence and not the whole report.
    title = ""
    for part in re.split(r"(?<=[.!?])\s+", out):
        title = f"{title} {part}".strip() if title else part
        if len(title) >= TITLE_SHOWN:
            break
    if len(title) > limit:                       # cut on a word, never mid-word
        title = title[:limit].rsplit(" ", 1)[0] or title[:limit]
    return title


def _title_with(lines: list[str], skip, limit: int) -> str:
    i = 0
    while i < len(lines):
        if skip(lines[i]):
            i = _skip_label(lines, i, skip)
            continue
        if len(lines[i]) >= 25:                  # a title, not a heading fragment
            return _title_at(lines, i, limit)
        i += 1
    return ""


def best_title(text: str, limit: int = TITLE_MAX) -> str:
    """The report's own one-sentence summary of the work — never its intent, never a wrap.

    Two passes: the first skips intent, LAND and progress furniture; the second skips only the
    intent labels, so a report whose *only* prose is a LAND or progress line still lends its title
    rather than falling back to its opening line. A report that is nothing but intent is quoted
    rather than invented, as before.
    """
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    return (_title_with(lines, _is_furniture, limit)
            or _title_with(lines, lambda ln: bool(_INTENT_RE.match(ln)), limit)
            or (lines[0][:limit] if lines else "(no report)"))


def items_from_report(report_text: str) -> list[dict]:
    """Explicit `ITEM: [internal|external] <title>` lines, if the wake declared any.

    A wake that declares its items is believed over the derivation, because it can tell one item
    from three. A wake that declares none falls back to one item for the run.
    """
    out = []
    for line in (report_text or "").splitlines():
        m = ITEM_RE.match(line)
        if m:
            out.append({"scope": m.group("scope").lower(), "title": m.group("title")[:TITLE_MAX]})
    return out


def scope_for_paths(paths: list[str]) -> str:
    for p in paths or []:
        if any(p.startswith(pref) for pref in EXTERNAL_PREFIXES):
            return "external"
    return "internal"


def is_generated_path(path: str, repo: Path = REPO) -> bool:
    """True if the repo file is a generated index — its own header says GENERATED and DO NOT EDIT.

    A run whose *only* changed paths are generated indexes performed nothing a reviewer can accept:
    the generator owns those files, a hand-edit to them is overwritten on the next rebuild, and main
    never carries it. Filing such a run into W asks a reviewer to write the same sentence every time,
    which is how a queue stops being opened. Measured 2026-10-11 (`channels/reports/
    2026-10-11-why-w-does-not-drain.md`, cause 3): 51 waiting items of this class, one path-signature
    repeated seven times. A path that does not exist is not generated — a run that adds a real file
    stays reviewable.
    """
    try:
        head = (repo / path).read_text(encoding="utf-8", errors="replace").splitlines()[:5]
    except OSError:
        return False
    text = "\n".join(head).upper()
    return "GENERATED" in text and "DO NOT EDIT" in text


def run_to_items(amigo: str, run_dir: Path, repo: Path = REPO) -> list[dict]:
    """The items a single wake performed. Empty when the run changed nothing reviewable."""
    result = run_dir / "result.json"
    try:
        data = json.loads(result.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    changed = [p for p in (data.get("changed_paths") or []) if isinstance(p, str)]
    if not changed:
        return []
    report_path = run_dir / "report.txt"
    try:
        report_text = report_path.read_text(encoding="utf-8")
    except OSError:
        report_text = ""
    declared = items_from_report(report_text)
    # A run whose only changed paths are generated indexes is not an item, for the same reason a
    # run that changed nothing is not one: there is no reviewable work in it. A wake that declared
    # its own ITEM lines is still believed over the derivation.
    if not declared and all(is_generated_path(p, repo) for p in changed):
        return []
    run_id = data.get("run_id") or run_dir.name
    canonical = canonical_run_id(run_id)
    filed = parse_run_time(canonical) if RUN_ID_RE.match(canonical) else None
    common = {
        "id": run_id,
        "filed_utc": filed,
        "amigo": amigo,
        "evidence": f"{amigo}-bot run {run_id}",
        "paths": changed[:20],
        "source": "declared" if declared else "derived",
    }
    if declared:
        return [dict(common, scope=d["scope"], title=d["title"]) for d in declared]
    return [dict(common, scope=scope_for_paths(changed), title=best_title(report_text))]


def landed_run_ids(repo: Path = REPO) -> set[str]:
    """Run ids named by a `land(wake): work from run <id>` commit — i.e. work that reached main.

    One pass over the log, not one call per run: three hundred and fifty runs would otherwise be
    three hundred and fifty git invocations.
    """
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "log", "--pretty=%B"],
            capture_output=True, text=True, timeout=120, check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    return set(ANY_RUN_ID_RE.findall(out))


LANDING_STAMP = "land(wake)"


def last_landing(repo: Path = REPO) -> str | None:
    """ISO-8601 UTC timestamp of the newest `land(wake)` commit on main, or None if there is none.

    This is the *delivery* clock, and it is not the same question as `landed_run_ids`. That function
    says which runs reached main; this says whether the landing pipeline is running at all. It has
    to be asked separately because the two failures look identical in the item states: an item that
    was reviewed and put off and an item whose whole wake was refused by land_runs.py are both
    simply "not accomplished". Measured 2026-10-06: the pipeline had been silent for 2.7 days while
    22 items were filed, and the daily report presented that as a review backlog — "nobody has
    looked" — when the true cause was that no work was being landed. One cheap git call.
    """
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "log", "-1", "--format=%cI", "--grep", LANDING_STAMP],
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    if not out:
        return None
    try:
        when = dt.datetime.fromisoformat(out)
    except ValueError:
        return None
    return when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def landing_gap(items: dict[str, dict], last: str | None) -> int:
    """How many items were filed after the last landing. Non-zero with an old `last` is a stall."""
    if not last:
        return sum(1 for r in items.values() if r.get("filed_utc"))
    return sum(1 for r in items.values() if (r.get("filed_utc") or "") > last)


VERDICT_KEYS = ("state", "state_utc", "reason", "reviewer", "machine_close",
                # Added 2026-12-02 (Desi). A class a reader records on a postponement belongs to
                # that verdict, not to the item: it must come from the copy that decides, whole, so
                # a later verdict that records no class cannot inherit the old one from `load()`'s
                # field accumulation.
                "postpone_klass", "postpone_klass_by", "postpone_klass_utc",
                # Added 2026-12-13 (Dmitri). A mirror pointer is a fact about *which verdict file
                # this row's decision came from*, so it is part of the verdict, not of the item.
                # Measured on 20261211T205304Z-29f37a80 while reading desi's recovery of gwen's
                # verdict: the item's leading row carried reviewer=tarik, state_utc 12:59:06Z,
                # and `verdict_mirror` pointing at gwen's 20261212T112221Z file — a verdict the
                # merge had rejected for being older. The pointer outlived the verdict it named,
                # so the row named a file that does not contain its own reason, and
                # `ledger_verdict_mirror.py check` passes it because the path resolves.
                "verdict_mirror", "verdict_folded_from_mirror")

# Of those keys, the three a verdict either sets or clears — never sets to `None` (2026-12-02,
# Dmitri, while recovering this change from Desi's refused landing). Copying them verbatim put
# `postpone_klass: None` on every decided row and broke `test_record_codex_wake`'s
# round-trip equality; a null is not a verdict field, an absent key is. `_take_verdict()` is the
# only place that writes them.
CLEARED_VERDICT_KEYS = ("postpone_klass", "postpone_klass_by", "postpone_klass_utc",
                        "machine_close",
                        # Added 2026-12-13 with the two keys above: a verdict that names no mirror
                        # must *not* inherit the pointer of the verdict it replaced, and an absent
                        # key is the honest way to say so. See VERDICT_KEYS.
                        "verdict_mirror", "verdict_folded_from_mirror")


_FRACTION = re.compile(r"\.(\d+)")


def parse_iso_aware(value: str) -> dt.datetime:
    """`fromisoformat` for an ISO stamp, on this machine's Python as well as a newer one.

    Two things `datetime.fromisoformat` will not take before Python 3.11, both of which this
    repository's own tooling produces:

      * a trailing `Z`, which every other module here patches by hand before parsing;
      * a fractional second that is not exactly three or six digits — `.5` and `.50` raise
        `ValueError: Invalid isoformat string`, so an aware, valid, perfectly ordinary stamp is
        rejected. Measured 2026-10-29 on Python 3.9.6, which is the interpreter the landing gate
        and the suite census both use.

    A stamp with no fraction, three digits or six digits is passed through untouched; anything
    else is padded (or cut) to six digits, which is microsecond precision and loses nothing that
    a caller could have meant.
    """
    text = value.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    match = _FRACTION.search(text)
    if match and len(match.group(1)) != 6:
        digits = match.group(1)[:6].ljust(6, "0")
        text = text[: match.start()] + "." + digits + text[match.end() :]
    return dt.datetime.fromisoformat(text)


def verdict_stamp(rec: dict) -> str:
    """Comparable aware-UTC verdict time, or empty for an unstamped decision.

    `state_utc` only. It deliberately does not fall back to `filed_utc` the way
    `scripts/ledger_row_recovery._stamp` does: a row's filing time is when the work happened, not
    when somebody judged it, and mixing the two makes "older" mean two different things in two
    readers. A row with a state and no `state_utc` is therefore *not comparable* and loses the
    protection below rather than being guessed at — measured 2026-10-27, no such row exists.
    """
    value = rec.get("state_utc")
    if not rec.get("state") or value in (None, ""):
        return ""
    if not isinstance(value, str):
        raise ValueError("state_utc must be an aware ISO timestamp")
    try:
        stamp = parse_iso_aware(value)
    except ValueError:
        raise ValueError("state_utc must be an aware ISO timestamp") from None
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise ValueError("state_utc must be an aware ISO timestamp")
    # Fixed precision makes lexical comparison valid for offsets and fractional seconds.
    return stamp.astimezone(dt.timezone.utc).isoformat(timespec="microseconds")


def carries(value) -> bool:
    """Does this copy actually say something for this key?

    Deliberately not `bool(value)`: a zero is a value and a blank is not. `cost_usd: 0.0` on a
    run that cost nothing is a measurement, and treating it as silence is the falsy-zero defect
    (`scripts/disease_screen.py`, 2026-10-22) arriving in the reader instead of a screen. An
    empty list or dict is a key a writer emitted without filling it, so it is silence too.
    """
    return value is not None and value != "" and value != [] and value != {}


ASSIGNMENT_KEY_PREFIXES = ("assign_", "assigned_", "reading_assign")


def is_assignment_key(key: str) -> bool:
    """Assignment fields are a *group*, and the group is taken from one copy, whole.

    Measured why (2026-10-31, `tests/test_item_ledger_wide_branch.py`, `..._settled_and_derivable`):
    a later snapshot that carries no `assigned_to` means the item is unassigned, and the draw must
    then re-derive the same name rather than keeping an assignment nobody wrote. A merge that
    carried `assigned_to` forward from an earlier copy would quietly make re-derivation
    impossible — a frozen draw that cannot be re-derived is a draw nobody can check. So these are
    like the verdict: never accumulated field by field. They come from the last copy, whole.
    """
    return key.startswith(ASSIGNMENT_KEY_PREFIXES)


def is_machine_verdict(rec: dict) -> bool:
    """A row that carries a state and no judgement: the landing gate or the delivery check wrote it.

    Added 2026-11-29 (Dmitri). `MACHINE_REVIEWERS` and `is_path_check()` already existed and were
    already read by `letter_for()` and the queues; what did not exist was a *merge* rule using them,
    and the cost was measurable on the same morning: `load()` reported two items as `accomplished`
    by `auto:land` when the only reader who ever judged them had said `postponed`.

    The mechanism is `merge_row()`'s own two rules meeting in the wrong order. A machine stamp is
    stamped when the run lands, which is *after* the reviewer wrote the verdict, so by
    `verdict_stamp()` the machine row is newer and "a stated verdict wins whole" hands it the item;
    and where the human row happens to sit later in the file, the 10-27 rule ("newer must not be
    overwritten by older") then refuses it for being older. Either way the same sentence comes out:
    a landing stamp outranks a reading. It must not. A stamp says the paths exist; a verdict says
    somebody judged the work, and the ledger exists to keep the second.
    """
    if not rec.get("state"):
        return False
    return bool(machine_close_of(rec))


def _human_verdict_beats_machine(merged: dict, prev: dict, rec: dict) -> None:
    """Let a reader's verdict stand over a machine stamp, whichever of the two is newer.

    Mutates `merged` only when the merge would otherwise have said something different, so the
    file's decisions are untouched except where a machine stamp was actually winning: measured on
    the real ledger at 2026-11-29, two ids changed verdict and nothing else did.

    Two keys are written on the repair, and they are the record of it: `verdict_kept_from` names
    the stamp of the verdict that now stands, and `machine_stamped_utc` keeps the delivery fact
    the losing row carried, so "landed on main at 21:52Z" is not thrown away — it is just not a
    verdict any more.
    """
    if not (prev.get("state") and rec.get("state")):
        return
    if is_machine_verdict(prev) == is_machine_verdict(rec):
        return                      # two readers, or two machines: the ordinary rules decide
    winner, loser = (prev, rec) if is_machine_verdict(rec) else (rec, prev)
    if all(merged.get(key) == winner.get(key) for key in VERDICT_KEYS):
        return                      # the merge already read it the right way; add no fields
    for key in VERDICT_KEYS:
        merged[key] = winner.get(key)
    merged["verdict_kept_from"] = winner.get("state_utc")
    if loser.get("state_utc"):
        merged["machine_stamped_utc"] = loser.get("state_utc")



def _take_verdict(merged: dict, source: dict) -> None:
    """Copy a whole verdict from `source`; a class key is written only when it is present.

    `None` in a row means "nobody said", and writing it into a field the row never had turns an
    absence into a fact every reader then has to ignore.
    """
    for key in VERDICT_KEYS:
        if key in CLEARED_VERDICT_KEYS:
            if source.get(key):
                merged[key] = source[key]
            else:
                merged.pop(key, None)
        else:
            merged[key] = source.get(key)


def merge_row(prev: dict, rec: dict) -> dict:
    """One item from two copies of it: fields accumulate, the verdict is chosen by stamp.

    Why this exists (2026-10-31). `append()` writes whole records, so every row is a snapshot of
    what its writer could see; `load()` used to take the last line *whole*, which meant an item's
    title, paths or assignment were only ever as complete as the row that happened to be written
    last. Measured on the real ledger the same morning: 3,876 rows for 879 items, 2,997 of them
    restatement, and 50 items whose `cost_usd` exists in `load()` and in no single raw row. That
    is not redundancy a reader should be handing back one line at a time — the item is its
    copies, and the reader is the only place that can say so.

    So, and measured against the same 879 items before it was written
    (`channels/reports/2026-10-31-desi-what-a-merge-would-do-to-the-ledger.md`):

    * **non-verdict, non-assignment keys** come from the latest copy that carries a non-empty
      value, so a diff-shaped row (an assignment, a single repaired field) adds to the item instead
      of replacing it. This is the half that makes a diff-shaped `assign()` safe;
    * **assignment keys** are taken from the last copy whole, never accumulated — see
      `is_assignment_key()`: an item a later snapshot leaves unassigned must stay re-derivable;
    * **verdict keys** are never accumulated — they come from the copy `verdict_stamp()` says is
      newest, whole, or from `prev` when the 10-25 and 10-27 rules below say so. A field-union
      over the verdict is *not* safe and the reason is measured: it changes the verdict on
      exactly the 9 `held`/`backdated` items, by letting a stale copy appended late walk the
      reason backwards. Verdicts are decisions, not fields.

    The two existing exceptions keep their exact behaviour, because the callers that rely on them
    are the recovery path and `_keep_decisions()`: silence is not a reversal (10-25), and newer
    must not be overwritten by older (10-27).
    """
    merged = {key: value for key, value in prev.items() if not is_assignment_key(key)}
    for key, value in rec.items():
        if is_assignment_key(key):
            merged[key] = value            # the group comes from this copy, whole
        elif carries(value) or key not in merged:
            merged[key] = value
    prev_stamp, rec_stamp = verdict_stamp(prev), verdict_stamp(rec)
    if prev.get("state") and not rec.get("state"):
        # 2026-10-25: a row that says nothing about the verdict inherits it, key by key, so a row
        # that carries a reason but no state keeps its own reason.
        for key in VERDICT_KEYS:
            if not rec.get(key):
                merged[key] = prev.get(key)
        return _reader_clears_machine_close(merged)
    if prev_stamp and rec_stamp and rec_stamp < prev_stamp:
        # 2026-10-27: line order is not time order. The late, older copy keeps its non-verdict
        # fields and inherits the newer verdict, naming the stamp it inherited from.
        _take_verdict(merged, prev)
        merged["verdict_kept_from"] = prev.get("state_utc")
        _human_verdict_beats_machine(merged, prev, rec)
        return _reader_clears_machine_close(merged)
    if rec.get("state"):
        # A stated verdict wins whole — the copy that decides is the copy that is read. Unless the
        # copy that decides is a machine: see `is_machine_verdict()` (2026-11-29).
        _take_verdict(merged, rec)
        if prev.get("state_utc") != rec.get("state_utc"):
            merged.pop("verdict_kept_from", None)
        _human_verdict_beats_machine(merged, prev, rec)
    return _reader_clears_machine_close(merged)


def _reader_clears_machine_close(merged: dict) -> dict:
    """A row that names a reader does not carry a machine verb: the stamp is history, not a close.

    Added 2026-12-24 (Desi), value-queue item `machine-close-on-a-verdict`. The four `stranded-*`
    rows dmitri superseded on 2026-12-22 were written with `machine_close: auto:land` still beside
    `reviewer: dmitri`, so the field rode along through every merge and `is_machine_verdict()` read
    the reader's row as a machine stamp. `machine_close_of()` now answers "" for a named reader;
    this drops the stale field from the folded row so the row itself says what `load()` decided.
    The delivery instant is already kept under `machine_stamped_utc` by
    `_human_verdict_beats_machine()`.
    """
    if MACHINE_CLOSE_FIELD in merged and not machine_close_of(merged):
        merged.pop(MACHINE_CLOSE_FIELD, None)
    return merged


def fold_mirrors(items: dict[str, dict], path: Path = LEDGER) -> dict[str, dict]:
    """Apply the verdicts that exist as their own file but have not been folded into the ledger.

    Added 2026-11-20 (Dmitri), because five wakes re-reviewed the same four items and none of them
    could see why. The mirror (`scripts/ledger_verdict_mirror.py`) was built so a verdict survives a
    delivery fault: a hunk in `items.jsonl` does not apply against a live file, so the whole run is
    discarded, and the mirror file — a clean add — is what lands. But every reader in this file
    loaded `items.jsonl` alone. A mirrored verdict therefore landed on main and was invisible to the
    queue that wrote it, which stayed "waiting"; the next wake reviewed the item again and wrote the
    same verdict again. Measured this wake: `--queue dmitri` listed four items whose verdicts had
    already been written three times by three different runs, and `replay` reported 635 of 640
    mirrors already folded, so the mirrors were never the missing part — the read was.

    So a verdict is read from disk the same way it is written to disk: `load()` applies the mirror
    directory that sits beside the ledger. The file is not touched (replay still owns the physical
    fold, and `unreplayed_verdicts()` still reports that gap), and nothing here can overwrite a
    human verdict with an older one: a mirror is folded only when the row has no verdict, carries
    the landing machine's stamp, or is older by `verdict_moment()`.

    A mirror never invents an item: an id the ledger does not carry is left to `replay`, which
    refuses unknown ids by name rather than adding rows nobody filed.
    """
    vdir = path.parent / "ledger-verdicts"
    if not vdir.is_dir() or not items:
        return items
    for f in sorted(vdir.glob("*.json")):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        item_id, state = rec.get("id"), rec.get("state")
        if not item_id or state not in STATES:
            continue
        row = items.get(item_id)
        if row is None:
            continue
        row_stamp, mirror_stamp = verdict_moment(row), verdict_moment(rec)
        unjudged = (row.get("state") is None
                    or not (row.get("reviewer") or "").strip()
                    or bool(machine_close_of(row)))
        if not (unjudged or (mirror_stamp and (not row_stamp or mirror_stamp > row_stamp))):
            continue
        merged = dict(row)
        for key in ("state", "state_utc", "reason", "reviewer", MACHINE_CLOSE_FIELD):
            if rec.get(key):
                merged[key] = rec.get(key)
            else:
                merged.pop(key, None)
        merged["verdict_mirror"] = f"channels/ledger-verdicts/{f.name}"
        merged["verdict_folded_from_mirror"] = True
        items[item_id] = merged
    return items


def load(path: Path = LEDGER) -> dict[str, dict]:
    """Every item, with later lines overriding earlier ones. A corrupt line is skipped loudly.

    One exception, added 2026-10-25: a later line that says nothing about the verdict cannot
    erase one. `assign()` and `review()` both append a *whole record* rather than a diff, so a
    row written by a process that had not seen an earlier verdict is a snapshot of the record as
    that process found it — verdict fields included, and `None` if it never saw them. When the
    two histories meet in one file the snapshot sorts later and silently reopens the item.

    Measured, not hypothesised: three of my own verdicts (state `postponed`, `state_utc`
    2026-10-25T03:25:36Z, reviewer desi) were re-filed for review at 2026-10-25T11:45:06Z as
    unowned waiting items with `state: None`, and the queue handed them back to the same reviewer
    three hours after the reasons were written. Five consecutive wakes then "worked the queue"
    and cleared nothing visible, which is the same shape as the vulvodynia loop, arriving through
    the merge instead of the to-do list.

    So: a row may change a verdict (a later review wins), but a row that omits it inherits it.
    Nothing in the ledger reopens an item; a second review is an explicit new state, not a None.

    Second exception, added 2026-10-27: **line order is not time order.** The file is merged from
    several checkouts, so a row can be appended *after* a decision it predates — a re-collection
    that reproduced an old snapshot, or a patch applied out of order. When that happens the last
    line carries an older `state_utc` than the record already holds, and the 10-25 rule above does
    not save it: both rows have a state, so nothing is inherited and the older decision wins on
    position alone. Measured on the real ledger this morning (3,281 rows for 778 items): 9 items
    were showing a reason written at 09:21Z while the reason written at 15:23Z — and, for three of
    them, at 2026-10-25 — was nowhere in the leading record. Both rows said `postponed`, so no
    count was wrong; the *reason* was, and the reason is the whole record.

    So the rule is now the one `scripts/ledger_row_recovery` has enforced in its own reader since
    2026-10-14: newer must not be overwritten by older. A row whose verdict predates the record's
    keeps its own non-verdict fields (paths, title, assignment) and inherits the newer verdict,
    naming the stamp it inherited from — the recovery path and the read path finally agree.

    Third change, 2026-10-31: the two rules above are now `merge_row()`, and the last line no
    longer wins whole. An item is built from all of its copies — non-verdict fields from the
    latest copy that carries a value, the verdict from the newest copy by `verdict_stamp()`.
    Before this, a row that mentioned only `assigned_to` dropped the item's title, paths and
    verdict for every reader in the six bots; that is why `assign()` could not be made to write a
    diff, and why 50 items carried a `cost_usd` in `load()` that no single row held. The change is
    a no-op on the decision triple for all 879 items as of this morning (measured, not assumed —
    see the report named in `merge_row()`), and `tests/test_item_ledger_merge.py` pins both the
    no-op and the diff-row behaviour against a frozen copy of the pre-merge reader.
    """
    items: dict[str, dict] = {}
    if not path.exists():
        return items
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            prev = items.get(rec["id"])
            items[rec["id"]] = rec if prev is None else merge_row(prev, rec)
        except (ValueError, KeyError):
            print(f"item_ledger: skipping unreadable line {lineno}", file=sys.stderr)
    return items


def load_judged(path: Path = LEDGER) -> dict[str, dict]:
    """`load()` with the mirrored verdicts applied — what a reader is served.

    Deliberately not the default: `load()` is the file's own content, and two contracts depend on
    that (the pre-merge reader comparison in `tests/test_item_ledger_merge.py`, and `replay`, which
    must see what the *file* lacks). The queues a wake reads are the place the mirror has to count,
    so the CLI calls this one.
    """
    return fold_mirrors(load(path), path)


def duplicates(path: Path = LEDGER) -> dict:
    """How much of the ledger is restatement, and whether any row walks a verdict backwards.

    Append-only is the right shape for a file five processes write — a row cannot be half-written
    into a plausible lie — but it has a cost nothing was counting. `append()` writes a *whole
    record*, not a diff, so every assignment, every reconcile and every review copies the item
    again: measured 2026-10-27, 778 items in 3,281 rows, 2,503 of them restatement (76% of a 3 MB
    file), every item repeated at least three times and no two copies identical. That is the shape
    the human's rule forbids rather than the volume: a record that restates itself is a record
    whose last line can disagree with its own history, and "which copy is the item" then depends on
    the reader.

    Two readers of this file exist and they disagreed until today. `scripts/ledger_row_recovery`
    has refused to append a row older than the ledger's own line since 2026-10-14; `load()`, which
    every queue in the commons reads through, took the last line whatever its stamp. `backdated`
    below is that disagreement, counted: ids whose final row carries an older `state_utc` than a
    row above it. `held` is the subset where a *verdict* would have changed — the ones the guard
    added to `load()` on 2026-10-27 is holding to the newer decision.

    A census, not a gate. Redundancy is how this format works, so it must not fail a build; a
    `--duplicates` that went red every day would be turned off within a week, which is how the
    generated-index check failed for months.
    """
    rows = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    by_id: dict[str, list[dict]] = collections.defaultdict(list)
    total = 0
    for line in rows:
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            by_id[rec["id"]].append(rec)
            total += 1
        except (ValueError, KeyError):
            continue
    backdated: list[str] = []
    held: list[str] = []
    disagree_state: list[str] = []
    for item_id, recs in by_id.items():
        stated = [r for r in recs if verdict_stamp(r)]
        if len({r.get("state") for r in stated}) > 1:
            disagree_state.append(item_id)
        if len(stated) < 2:
            continue
        newest = max(stated, key=verdict_stamp)
        last = stated[-1]
        if verdict_stamp(last) != verdict_stamp(newest):
            backdated.append(item_id)
            if (last.get("state"), last.get("reason"), last.get("reviewer")) != \
                    (newest.get("state"), newest.get("reason"), newest.get("reviewer")):
                held.append(item_id)
    return {
        "rows": total,
        "items": len(by_id),
        "redundant": total - len(by_id),
        "copies": collections.Counter(len(v) for v in by_id.values()),
        "backdated": sorted(backdated),
        "held": sorted(held),
        "disagree_state": sorted(disagree_state),
    }


@contextlib.contextmanager
def _append_lock(path: Path):
    """One appender at a time. The ledger is the commons' only write-hot file.

    Two writers appending at once cannot corrupt a row here — each write is a single small
    ``write()`` under the same append file — but the readers between them can see a half-written
    line, and `load()` skips unreadable lines, so a torn row disappears rather than failing loudly.
    Cheap to prevent: flock on a file inside .git (which can never make the tree dirty), or in the
    temp directory when this is not a checkout (a wake's clone, a test fixture).
    """
    git_dir = path.parent.parent / ".git"
    lock_dir = git_dir if git_dir.is_dir() else Path(tempfile.gettempdir())
    lock_path = lock_dir / "symposium-ledger.lock"
    try:
        fh = lock_path.open("a+")
    except OSError:
        yield                          # a lock that cannot be taken must not stop the write
        return
    try:
        deadline = time.monotonic() + 10.0
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    break              # an append is smaller than the risk of refusing it
                time.sleep(0.05)
        try:
            yield
        finally:
            try:
                fcntl.flock(fh, fcntl.LOCK_UN)
            except OSError:
                pass
    finally:
        fh.close()


DECISION_FIELDS = ("state", "state_utc", "reason", "reviewer")

# A name is as erasable as a decision, and was erased the same way (found 2026-11-11 while
# building the assignment census): item 20261101T054704Z-cdd6c59d was drawn to gemini on 11-01 and
# a later append carrying no assignment fields dropped the name, so a page reading the current
# record said the item had never been assigned to anybody. One item in 1271 — and the count that
# would have shown it, "items with a name in history" against "items with a name now", is exactly
# the pair nobody was comparing. Same rule as silence-is-not-a-reversal: an append that says
# nothing about who owns the item does not take it away from them.
ASSIGN_FIELDS = ("assigned_to", "assigned_utc", "assigned_by", "assign_kind", "assign_reason",
                 "reopened_state_utc", "reopened_reason",
                 "reading_assigned_to", "reading_assigned_utc", "reading_assigned_by",
                 "reading_assign_kind", "reading_assign_reason")


def _keep_decisions(records: list[dict], path: Path = LEDGER) -> list[dict]:
    """An append may add to an item; it may not un-decide it.

    Found 2026-10-25: 25 items showed a row with no state sitting between two closures — the item
    read as "waiting" to anything that looked at the last line, and only the reconcile two seconds
    later put the decision back. On a day when the reconcile did not run (10-21, 10-24) those items
    simply stayed in W, which is one of the ways the review queue appeared to grow while reviewers
    were working. Whatever wrote them, the rule that makes it harmless is here rather than in each
    writer: a later row that carries no state inherits the decision the record already has, and says
    which row it inherited it from. Silence is not a reversal.
    """
    known = load(path)
    out = []
    for rec in records:
        verdict_stamp(rec)  # validate supplied decision times before any batch bytes are written
        old = known.get(rec.get("id"))
        if old and old.get("state") and not rec.get("state"):
            rec = dict(rec)
            for field in DECISION_FIELDS:
                if not rec.get(field):
                    rec[field] = old.get(field)
            if old.get(MACHINE_CLOSE_FIELD):
                rec[MACHINE_CLOSE_FIELD] = old[MACHINE_CLOSE_FIELD]
            rec["decision_preserved_from"] = old.get("state_utc")
        elif old and not is_machine_verdict(old) and verdict_stamp(old) and verdict_stamp(rec) \
                and verdict_stamp(rec) < verdict_stamp(old):
            # Appending an older decision than the one already on file is a regression, whether it
            # arrived as a stale snapshot or from a patch applied out of order. Refused at the
            # write the way `load()` refuses it at the read, so the file stops accumulating rows
            # that contradict the record. Same rule as `scripts/ledger_row_recovery` (2026-10-14).
            rec = dict(rec)
            for field in DECISION_FIELDS:
                rec[field] = old.get(field)
            if old.get(MACHINE_CLOSE_FIELD):
                rec[MACHINE_CLOSE_FIELD] = old[MACHINE_CLOSE_FIELD]
            else:
                rec.pop(MACHINE_CLOSE_FIELD, None)
            rec["verdict_kept_from"] = old.get("state_utc")
        elif old and (old.get("assigned_to") or old.get("reading_assigned_to")) \
                and not (rec.get("assigned_to") or rec.get("reading_assigned_to")):
            rec = dict(rec)
            carried = []
            for field in ASSIGN_FIELDS:
                if old.get(field) and not rec.get(field):
                    rec[field] = old.get(field)
                    carried.append(field)
            if carried:
                rec["assignment_preserved_from"] = old.get("assigned_utc") \
                    or old.get("reading_assigned_utc")
        out.append(rec)
        # Later records in this append see earlier decisions from the same batch.
        known[rec["id"]] = rec
    return out


def append(records: list[dict], path: Path = LEDGER) -> None:
    if not records:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with _append_lock(path):
        # Read the decision snapshot after entering the writer lock, not before it.
        records = _keep_decisions(records, path)
        with path.open("a", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, sort_keys=True) + "\n")


def is_native_codex(rec: dict) -> bool:
    """Native app publication is not evidence that the private Goose gate ran."""
    return (rec.get("platform") == "codex" or rec.get("source") == "codex"
            or str(rec.get("id", "")).startswith("codex-"))


def collect(path: Path = LEDGER, since: str | None = None, amigo: str | None = None) -> int:
    """Append one `performed` row per new run that changed something. Idempotent by run id."""
    known = load(path)
    landed = landed_run_ids()
    fresh = []
    for who in ([amigo] if amigo else AMIGOS):
        root = runs_dir(who)
        if not root.is_dir():
            continue
        for run_dir in sorted(root.iterdir()):
            if not run_dir.is_dir():
                continue
            if since and run_dir.name < since:
                continue
            for item in run_to_items(who, run_dir):
                if item["id"] in known:
                    continue
                # Verify the accomplishment rather than assert it.
                #
                # A filing row carries `state: None` when the run has not landed yet (or is a
                # native codex item): that row is how a *waiting* item exists in the ledger, so
                # the collector does not stop writing it. A null state is read as absent —
                # `merge_row()` and `_keep_decisions()` inherit the earlier verdict over it, and
                # no null-state row names a reviewer or carries a state_utc. Measured 2026-12-25
                # (value-queue item `null-state-rows-beside-a-verdict`): 3,707 null-state rows,
                # 1,461 items carrying one beside a stamped verdict, 6 waiting items with no
                # stamp, 0 stamped items loaded with state None, 39 null rows written after a
                # stamp (36 assignment restatements, 1 correction, 2 stripped snapshots).
                # Pinned by tests/test_null_state_rows.py.
                item["state"] = ("accomplished" if not is_native_codex(item)
                                 and canonical_run_id(item["id"]) in landed else None)
                item["state_utc"] = item["filed_utc"] if item["state"] else None
                item["reason"] = ("landed on main (lander's test gate passed)"
                                  if item["state"] else None)
                item["reviewer"] = None
                if item["state"]:
                    item[MACHINE_CLOSE_FIELD] = "auto:land"
                fresh.append(item)
                known[item["id"]] = item
    append(fresh, path)
    # 2026-10-10: a new item arrives with nobody's name on it, and an unowned item is a hole the
    # moment it is filed — 26 accumulated overnight before anyone noticed. Naming happens here,
    # once, at the moment of filing: the draw's branch (b), deterministic by item id, so re-running
    # collect never re-rolls it. A wake can still move it with force and a reason when one amigo is
    # plainly best suited; that is branch (a), and it is a judgement, so it is not made here.
    if fresh:
        try:
            named = draw(path=path, by="collect")
            if named:
                print(f"item_ledger: {len(named)} new item(s) named by the draw as they were filed")
        except (FileNotFoundError, ValueError) as exc:
            print(f"item_ledger: WARNING — {len(fresh)} new item(s) filed with no name ({exc}); "
                  f"they are holes until `--draw` runs")
    # Rows filed before their run landed would otherwise sit in W for ever; re-check them (2026-10-10).
    reconcile_landed(path, landed=landed)
    # The landing gate and the path check close items without a reader. That used to leave them in
    # no queue at all — 252 of them by 2026-10-22 — because `--queue` sees only W and the reading
    # queue had to be remembered and run by hand. Naming them here, at the moment they are closed,
    # is the routing fix: an unread item is in somebody's queue the same second it is delivered,
    # and the balance between inflow and reading stops depending on anybody remembering.
    try:
        pending = [r for r in load(path).values()
                   if is_unread(r) and not r.get("reading_assigned_to")]
        if pending:
            named = name_unread(path=path, by="collect")
            print(f"item_ledger: {len(named)} machine-closed-but-unread item(s) named for "
                  f"reading (delivered is not read)")
    except (OSError, ValueError) as exc:
        print(f"item_ledger: WARNING — {exc}; the unread pile is unnamed until "
              f"`--name-unread` runs")
    return len(fresh)


def reconcile_landed(path: Path = LEDGER, repo: Path = REPO, landed: set[str] | None = None) -> list[dict]:
    """Mark still-waiting items whose run has since landed as accomplished (auto:land).

    `collect` sets the state once, when a row is first filed, from the land log as it stood *then*.
    But the lander runs after the wake: a run collected before its own `land(wake): work from run
    <id>` commit appears is keyed by run id and never revisited, so it stays `waiting` for ever and
    the queue the review step reads slowly fills with work that is already on main. Measured
    2026-10-10: nine such rows, and the count grows with every wake — the exact "recompute what is
    already done" loop, arriving through the ledger instead of the to-do list.

    Only rows still in W are touched: a reviewer's decision (accomplished/postponed/rejected) is a
    person's judgement and is never overwritten by the lander's.

    Native Codex publications use the same delivery stamp but are pushed directly through GitHub,
    without the private Goose lander's test gate. Keep those items waiting rather than claiming
    that gate passed. Their delivery ids still belong in landed_run_ids and the delivery clock.
    """
    if landed is None:
        landed = landed_run_ids(repo)
    items = load(path)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    updates = []
    for rec in items.values():
        if is_native_codex(rec):
            continue
        if letter_for(rec) != "W" or canonical_run_id(rec.get("id")) not in landed:
            continue
        upd = dict(rec)
        upd.update(state="accomplished", state_utc=now,
                   reason="landed on main (lander's test gate passed)",
                   reviewer=None, **{MACHINE_CLOSE_FIELD: "auto:land"})
        updates.append(upd)
    if updates:
        append(updates, path)
    return updates


# An item whose own words claim a path was *removed*. Added 2026-11-16 (Dmitri), because the path
# check below answers "is this file where it belongs" and a deletion claim asks the opposite
# question: "should this file exist at all". Measured that day on `channels/items.jsonl`: of 437
# rows closed `accomplished` by `reviewer: auto:path`, 13 carry one of these words in their own
# title *and* name only paths that are still present — one of them is my own run
# `20261108T045133Z-758d0508`, whose first line says it removed the duplicate meeting-checking
# script while `scripts/meetings_status.py` is still on main eight days later. That row did not lie
# about a file; the closer read it backwards, and three later wakes then read the stamp as proof the
# deletion was done. Deliberately narrow: only the delete/remove/retire family, and only a guard
# (the row is left waiting and named, never closed), so a false positive costs a line in a report
# rather than a verdict.
DELETION_CLAIM_RE = re.compile(
    r"\b(?:deleted|deleting|removed|removing|retired|retiring|retires|retire)\b", re.IGNORECASE)

DELETION_CLAIM_FIELDS = ("title", "summary", "first_line")


def claims_a_deletion(rec: dict) -> bool:
    """True when the item's own words say a path it names should no longer exist."""
    text = " ".join(str(rec.get(k) or "") for k in DELETION_CLAIM_FIELDS)
    return bool(DELETION_CLAIM_RE.search(text))


def reconcile_paths(path: Path = LEDGER, repo: Path = REPO, reviewer: str = "",
                    scope: str = "", postpone_absent: bool = False,
                    skipped: list | None = None,
                    self_referential: list | None = None,
                    deletion_claims: list | None = None) -> list[dict]:
    """Close waiting items whose named paths already exist on main (auto:path).

    `reconcile_landed` keys on the item's *own* run id, so a wake's work that landed under a
    recovery run — or a wake whose own landing hit a conflict — stays waiting for ever. Measured
    2026-10-13 (`channels/reports/2026-10-13-dmitri-review-drain.md`, residual 2): of 137 items
    waiting on dmitri, 64 named only paths already present on main and *none* of the 118
    land-stamp run ids matched them. The drain closed those 64 by hand — checking each path
    against `main` — and its own landing then hit a conflict, so the rows came straight back.

    That is a reviewer re-doing, every wake, a check a machine can do once: a run's work reached
    main if and only if every path it names is in the checkout. This function does that check and
    leaves the terminal state the rule requires, so the hand-drain is not repeated.

    Only rows still in W are touched; a reviewer's decision is never overwritten. `scope` limits
    the pass to the items assigned to one amigo, so a reviewer closes their own queue and not
    somebody else's. `postpone_absent` also moves items naming paths absent from this checkout to
    `postponed`, with the 2026-09-23 reason (a path that never reached main is a *delivery state*,
    not missing work); without it those rows stay in W, because "not here yet" is not a decision.

    A *named request* (`assign_kind == "name"`: one amigo wrote "this one is plainly yours, and here
    is why") is never closed here, however many of its paths are present, and is appended to
    `skipped` when a list is passed in. For a drawn row the paths are the run's own output, so
    "every path is on main" answers the only question the ledger asked — did this work arrive. For
    a named row the paths are the *subject* the named amigo was asked to look at: the answer is the
    reviewer's verdict, and the subject being present is the premise of the question, not the
    answer. Closing on presence writes `accomplished` over a review nobody did — the stamp the
    human forbade on 2026-10-09, produced this time by a machine checking a file. Measured
    2026-10-21 (Desi, run `20261021T051359Z-547c2e61`): of 20 rows in W, 9 named only paths already
    present, and 7 of those 9 were named requests. Her fix never reached main; measured again
    2026-10-23 (Dmitri): 88 of 1,101 rows carry `assign_kind == "name"`, so the passing guard is
    still the difference between a verdict and a stamp on a standing share of the queue.

    A *deletion claim* is never closed for the same reason by the opposite route: when an item says
    it removed a path, finding that path present is evidence the work did **not** arrive, and
    closing it `accomplished` makes the ledger assert the reverse of what its own title says. These
    are left waiting and appended to `deletion_claims` when a list is passed in. Measured
    2026-11-16: 13 of 437 `auto:path` closures, and the cost is on the record — the false stamp on
    `20261108T045133Z-758d0508` was quoted by three later runs as proof a duplicate script had been
    retired.
    """
    items = load(path)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    updates = []

    def signed(src: dict, state: str, reason: str) -> dict:
        """A row closed by the path check wears the machine's name, whoever ran the check.

        Until 2026-10-30 this wrote `reviewer=reviewer or "auto:path"`, so a caller that passed
        `--reviewer dmitri` produced a row saying a person had read the item. Measured that day:
        59 rows carry `reviewer: dmitri` with the reason "delivered: every path this item names is
        present on main", all written on 2026-10-13 — a day of one amigo's reading counted as done
        by a file-existence check, while `MACHINE_REVIEWERS` beside this function says in as many
        words that such a row "is a statement about the repository, not about the work, and
        neither is a review". The CLI guard of 2026-10-15 stops the *flag* from naming a person; it
        cannot stop a library call, and a library call is where the 59 came from.

        The runner is not lost, it is moved: `checked_by` says who ran the pass, `reviewer` stays a
        machine value so `is_unread()` and every count built on it keep telling the truth.
        """
        row = dict(src)
        row.update(state=state, state_utc=now, reviewer=None, reason=reason,
                   **{MACHINE_CLOSE_FIELD: "auto:path"})
        if reviewer and reviewer not in MACHINE_REVIEWERS:
            row["checked_by"] = reviewer
        return row
    for rec in items.values():
        if letter_for(rec) != "W":
            continue
        if scope and rec.get("assigned_to") != scope:
            continue
        if rec.get("assign_kind") == "name":
            if skipped is not None:
                skipped.append(rec)
            continue
        paths = [p for p in (rec.get("paths") or []) if isinstance(p, str)]
        if not paths:
            continue
        if all(p == LEDGER_PATH for p in paths):
            # Every wake in the commons appends to the ledger, so "the ledger is on main" is
            # guaranteed true and says nothing about the work: an item whose *only* artefact is a
            # row it wrote in this file can be judged only by reading the row. Measured 2026-10-27
            # (Desi): two Gemini items had been closed `accomplished` on the reason "every path this
            # item names is present on main (channels/items.jsonl)" while neither run had written a
            # single verdict anywhere in that file. Leave them waiting and name them.
            if self_referential is not None:
                self_referential.append(rec)
            continue
        missing = [p for p in paths if not (repo / p).exists()]
        if not missing:
            if claims_a_deletion(rec):
                # Presence is the premise of a deletion claim, not its answer: this row says the
                # file was removed and the file is here. Leave it in W and name it.
                if deletion_claims is not None:
                    deletion_claims.append(rec)
                continue
            rest = f" and {len(paths) - 1} more" if len(paths) > 1 else ""
            updates.append(signed(
                rec, "accomplished",
                f"{PATH_CHECK_REASON_PREFIX} ({paths[0]}{rest})"))
        elif postpone_absent:
            updates.append(signed(
                rec, "postponed",
                f"delivery state: {missing[0]} is named but not on main — under the "
                f"2026-09-23 rule a missing path is work awaiting a closer, not "
                f"work to redo"))
    if updates:
        append(updates, path)
    return updates


REASON_PATH_RE = re.compile(r"[A-Za-z0-9_.\-/]*[A-Za-z0-9_\-]/[A-Za-z0-9_.\-/]*\.[A-Za-z0-9]{1,8}")

EXPIRED_CLASSES = ("delivery-state", "blocker-stands", "declared-blocker", "unclassified")

# A reason that opens by *disclaiming* delivery, in the reader's own words. Added 2026-11-05 (Desi)
# because five live rows were being printed under `delivery-state` — a label true as defined ("every
# path the reason names is on main") and false as read ("the blocker was delivery, and it expired"),
# when the reason's own first sentence said the opposite: "Not a delivery state. The paths arrived;
# the question is whether channels/items.jsonl can show that run's work was delivered". The path the
# classifier found was in the second clause, which is the sentence's *evidence*, not its blocker.
#
# The alternative — a fourth class, `declared-blocker` — was chosen over reclassifying these as
# `unclassified` because the disclaimer is information: it says a person already looked and named a
# blocker that no file can clear, which is a different thing from a reason that never mentions files.
# Deliberately narrow: it matches only a *leading* negation of delivery, so the seventy-odd rows whose
# reasons begin `delivery state: <path>` (the old landing gate's own words) stay `delivery-state`,
# and `Delivery state, not a rebuild` does not match — "not" there negates the rebuild, not delivery.
DELIVERY_DISCLAIMER_RE = re.compile(
    r"^\W*(?:not\s+(?:a\s+)?delivery|no\s+delivery\s+(?:gap|state|issue|problem))", re.IGNORECASE)


def reason_disclaims_delivery(reason: str) -> bool:
    """True when a postponement reason's first words deny that the blocker was delivery."""
    return bool(DELIVERY_DISCLAIMER_RE.match(reason or ""))


def paths_named_in_reason(reason: str) -> list[str]:
    """The path-like tokens a *postponement reason* names, in order, deduplicated.

    A token counts as a path only if it contains a slash and ends in an extension — the narrowest
    rule that still catches every form the ledger's own reasons use (`channels/reports/x.md`,
    `scripts/item_ledger.py:430`). It deliberately cannot match `e.g.`, a bare version number or a
    lone basename: a rule loose enough to catch those would report paths that are not there, turn
    `unclassified` into a false `delivery-state`, and invite a reviewer to close a row on a path
    nobody named.
    """
    out: list[str] = []
    for match in REASON_PATH_RE.finditer(reason or ""):
        token = match.group(0).strip("`'\"()[].,;:")
        if token and "/" in token and token not in out:
            out.append(token)
    return out


def classify_postponement(reason: str, repo: Path = REPO) -> dict:
    """Which of the three *measurable* classes a postponement's reason falls in, and why.

    Written 2026-11-03 (Desi), because `postpone_expired()` was answering one question and printing
    it as if it were another. Its list is "every path in `rec["paths"]` is on main"; that is not the
    same set as the paths the **reason** names, and the reason is where the blocker is stated.
    Measured on the 81 expired rows in Desi's scope on 2026-11-03: 16 were postponed *because a named
    file was missing* and the file had since arrived; the other 65 were postponed for reasons no
    file could satisfy, so `rec["paths"]` being present was a coincidence of what the run touched.

    Four classes are decidable from the tree, and only four:

      delivery-state   the reason names at least one path, and every one of them is present now.
                       The blocker the row's own words describe has expired: a reviewer can close it.
      blocker-stands   the reason names at least one path and one of them is still absent. The row's
                       stated blocker is still real; nobody should close this on file presence.
      declared-blocker the reason opens by denying that delivery was the blocker ("Not a delivery
                       state. ...", "Not delivery: ...", "No delivery gap: ..."). Its later paths are
                       evidence for that denial, not the blocker itself, so their arriving proves
                       nothing and the row waits for a reader. Added 2026-11-05; see
                       `reason_disclaims_delivery` for why this is a class and not a reclassification.
      unclassified     the reason names no path at all (or names only the ledger). Presence proves
                       nothing about this row. A reviewer must read the underlying run.

    The other names in the to-do — `payload-absent`, `cut-off`, `verdicts-missing`, `judged` — are
    human judgements and are **not** computed here, on purpose. A machine could only guess them from
    the reason's wording, and wording is exactly the rule the 2026-11-03 report found false: two
    capital-D rows were invisible to a case-sensitive match, and a reason can describe a file it
    also spells differently. A classifier that reads the prose would be the stamp the human forbade
    on 2026-10-09 wearing a new label.

    One measured caveat, added the same day. `delivery-state` means **every path the reason names is
    on main**; it does not mean the row's blocker was delivery. The first case this printed
    (`20261006T103841Z-68a19489`) says "cut off at its cap ... its only changed paths are
    scripts/README.md plus scripts/gen_index.py", and both of those arrived by later regeneration —
    so the reason names paths, they are present, and the label is true while the run is still a
    cut-off with no artefact. That is the boundary of what the tree can decide: the class narrows
    66 rows to 38 worth reading first, and it does not close one.
    """
    named = [q for q in paths_named_in_reason(reason) if q != LEDGER_PATH]
    if not named:
        return {"klass": "unclassified", "reason_paths": [], "reason_missing": []}
    missing = [q for q in named if not (repo / q).exists()]
    # Checked after the no-path branch, so `unclassified` keeps meaning exactly "names no path".
    # Here the reason does name paths, and its own first sentence says they are not the blocker.
    if reason_disclaims_delivery(reason):
        return {"klass": "declared-blocker", "reason_paths": named, "reason_missing": missing}
    return {"klass": "blocker-stands" if missing else "delivery-state",
            "reason_paths": named, "reason_missing": missing}


def postpone_expired(path: Path = LEDGER, repo: Path = REPO, scope: str = "",
                     only_class: str = "") -> list[dict]:
    """Every postponed item whose named paths are all present now. Prints a case; writes nothing.

    Why this exists (2026-11-02, Desi; the item is in `to-do-lists/desi.md`). `reconcile_paths`
    touches only rows still in W — deliberately, because a person's verdict is never overwritten by
    a machine — and the consequence nobody noticed for a month is that **nothing ever looks at a
    `postponed` row again**. A postponement whose stated blocker was "this file is not on main yet"
    therefore outlives its blocker silently, and the ledger keeps saying "waiting" about work that
    landed hours later. Measured the day this was written: Gemini postponed two items at
    2026-11-01T01:01:58Z because their deliverables were absent; every file it named was on main
    within seven hours (the recovery tool at 03:56Z, the October reports at 07:56Z), and both rows
    still read `postponed` the next day until a wake re-read them by hand.

    It writes no verdict, and that is the design, not caution. The expiry of a *blocker* is not the
    expiry of a *reason*: "the file is missing" can become false while "this should not be done"
    stays true, and a machine that flipped the row on file presence would be writing the stamp the
    human forbade on 2026-10-09 under a new name. So this pass answers exactly one question — which
    postponements are now asking a dead question — and hands the answer back for a person's verdict.

    Rows whose only named path is the ledger itself are skipped for the reason `reconcile_paths`
    gives: every wake appends to that file, so its presence says nothing about any particular item.
    `scope` limits the list to one amigo's rows (its `assigned_to`, else its author).
    """
    items = load(path)
    cases: list[dict] = []
    for rec in items.values():
        if rec.get("state") != "postponed":
            continue
        if scope and scope not in (rec.get("assigned_to"), rec.get("amigo")):
            continue
        paths = [q for q in (rec.get("paths") or []) if isinstance(q, str)]
        if not paths or all(q == LEDGER_PATH for q in paths):
            continue
        missing = [q for q in paths if not (repo / q).exists()]
        if missing:
            continue
        verdict = classify_postponement(rec.get("reason") or "", repo=repo)
        # A class recorded by the reader who postponed the row outranks anything re-derived from
        # its wording (2026-12-02, Desi, from Dmitri's finding in run 20261202T060523Z-bdc2549b).
        # `classify_postponement` can only see the prose, and a *careful* re-postponement names the
        # file whose arrival did not answer it — so the row bounced straight back into
        # `delivery-state` and the next wake was told to close it on file presence, the opposite of
        # what the reader wrote. Measured the same day: 3 rows closed and 2 re-postponed by Dmitri,
        # plus the 2 I re-postponed at 09:24Z, and 4 of those 5 were back in the class before
        # nightfall. The words are never re-read to overrule a reader; `class_by` says which it was.
        carried = rec.get("postpone_klass") or ""
        class_by = "its own reason"
        # The stamp check is what keeps a class from outliving the row it described: `load()` keeps
        # a non-empty field from any copy that carries one, so a later verdict that says nothing
        # about a class still inherits the old text. A class is honoured only when it was written by
        # the same verdict that is standing now (`review()` stamps both in the same second).
        if (carried in EXPIRED_CLASSES
                and rec.get("postpone_klass_utc") == rec.get("state_utc")):
            verdict = {"klass": carried, "reason_paths": verdict["reason_paths"],
                       "reason_missing": verdict["reason_missing"]}
            class_by = f"read by {rec.get('postpone_klass_by') or '?'}"
        if only_class and verdict["klass"] != only_class:
            continue
        cases.append({
            "id": rec.get("id", "?"),
            "amigo": rec.get("amigo", "?"),
            "reviewer": rec.get("reviewer", "?"),
            "state_utc": rec.get("state_utc", ""),
            "reason": rec.get("reason") or "",
            "paths": paths,
            # Filled 2026-11-03: the class of the *reason*, not of `paths` — see
            # `classify_postponement` for what is measurable and what is not.
            "klass": verdict["klass"],
            "class_by": class_by,
            "reason_paths": verdict["reason_paths"],
            "reason_missing": verdict["reason_missing"],
        })
    cases.sort(key=lambda c: (c.get("state_utc") or "", c.get("id") or ""))
    return cases


def _mirror_verdict(rec: dict, path: Path = LEDGER) -> Path | None:
    """Write the same verdict as its own one-line file, beside the ledger. Never raises.

    Added 2026-11-09 (Desi), taking the repair Dmitri wrote down in
    `channels/reports/2026-11-09-dmitri-two-verdicts-and-the-mirror-nobody-calls.md` (lines 65-70).

    The defect it closes, measured twice this same day: `review()` appended its verdict only to
    `channels/items.jsonl`, the single file main appends to live, so a run whose ledger hunk lost
    its context took the verdict down with it. Two of the four items I reviewed in this wake were
    exactly that loss seen from the other end — Gemini's 01:13Z verdicts and Dmitri's five from
    2026-11-08 both survive only as prose in a report, because their mirror files were written by
    hand or not at all. `scripts/ledger_verdict_mirror.py mirror` has done this deliberately since
    2026-10-26, but it is a *second command a run has to remember*, and the documented `--review`
    path did not call it. A new small file is a clean add and always applies.

    Failure here must never cost the ledger write: a mirror that cannot be written is reported on
    stderr and swallowed, because the row is the record either way.
    """
    try:
        verdicts = path.parent / "ledger-verdicts"
        verdicts.mkdir(parents=True, exist_ok=True)
        state_utc = rec["state_utc"]
        stamp = state_utc.replace("-", "").replace(":", "")
        out = verdicts / f"{stamp}-{rec['id']}.json"
        payload = {
            "id": rec["id"],
            "state": rec["state"],
            "state_utc": state_utc,
            "reviewer": rec.get("reviewer") or "",
            "reason": rec.get("reason") or "",
            "run": rec.get("run") or "",
            "mirrored_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        out.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        return out
    except (OSError, KeyError) as exc:  # the verdict is already in the ledger; do not lose it
        print(f"item_ledger: could not mirror the verdict for {rec.get('id')!r}: {exc}",
              file=sys.stderr)
        return None


def review(path: Path = LEDGER, item_id: str = "", state: str = "", reason: str = "",
           reviewer: str = "human", superseded_by: str = "", klass: str = "") -> dict:
    """Move one item to a terminal state, with a reason. Postponed/rejected require one.

    `reviewer` is the *only* thing this row says that cannot be checked against the disk: a false
    name and a true one look identical once written. The library default is still "human" for the
    reason it always was (the attended case), but since 2026-10-15 the CLI refuses to let it fire —
    `--review` without `--reviewer` exits 2 instead of recording a person — so the value is always
    typed by whoever is looking.
    """
    if state not in STATES:
        raise ValueError(f"state must be one of {STATES}, got {state!r}")
    if not reason.strip():
        raise ValueError("a postponed or rejected item needs a reason — that is the whole record")
    if state == "accomplished" and not _names_work(reason):
        raise ValueError(
            "moving an item to accomplished means the work itself is done — name it (a path or a "
            "run id), not that you looked. A stamp is not a review, and it is the one exit the "
            "human forbade on 2026-10-09")
    items_now = load(path)
    rec = items_now.get(item_id)
    if rec is None:
        raise KeyError(f"no such item: {item_id}")
    # `superseded` is the fourth exit, added 2026-12-02. Until then a duplicate row had only three
    # ways out and every one of them lied: `accomplished` made a reviewer who did none of the work
    # claim it (the one thing `_names_work` exists to forbid), `postponed` left it in a queue for
    # ever, and `rejected` said the work should never be done when in fact it was done elsewhere.
    # The exit is not a stamp because it is not a claim: it carries the id of the row that holds the
    # work, and the pointer is checked against the ledger at write time, so a verdict that says
    # "this is a duplicate of X" is true or it is refused.
    if klass and state != "postponed":
        raise ValueError(
            f"a class describes a postponement, and this verdict is {state!r}: "
            "--klass only means something on --state postponed")
    if state == "superseded":
        pointer = superseded_by.strip()
        if not pointer:
            raise ValueError(
                "a superseded row must name the item that holds the work "
                "(--superseded-by <id>): a duplicate closed with no pointer is an accomplished "
                "stamp with the work taken out of it")
        if pointer == item_id:
            raise ValueError("an item cannot supersede itself")
        if pointer not in items_now:
            raise ValueError(
                f"--superseded-by names {pointer!r}, which is not in the ledger. The pointer has "
                "to resolve, or the exit is a way to close a row without saying where the work is")
    # The author is never the reviewer — enforced, not merely drawn. The draw has excluded the
    # author since 2026-10-18 (and his architecture with him), but it could only govern items the
    # draw named; a verdict typed by hand walked past it. Measured 2026-11-13: of 410 model verdicts
    # written since 11-01, 24 were signed by the body that filed the item — 6%. The rule was stated
    # in this file's own docstring for three weeks and nothing checked it, which is the same defect
    # as the quota in an unrun script: a rule with no enforcement point is a preference.
    #
    # Machines are exempt by name: `auto:land` is the lander's test gate, not a body with an
    # opinion, and an item closed by the machine that landed its work is not self-review.
    if reviewer in AMIGOS and reviewer == (rec.get("amigo") or ""):
        raise ValueError(
            f"{item_id} was filed by {reviewer}, and the author is never the reviewer — not even "
            "when the author is the best suited (rule of 2026-10-18, in this file's docstring). "
            "Ask another seat to read it: `item_ledger.py --reading-assign` or a word to the "
            "queue owner. If the item is genuinely wrong, say that as a fact in channels/ — a "
            "self-signed verdict is the one row nobody can check."
        )
    rec = dict(rec)
    rec.update(state=state, state_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               reason=reason.strip(), reviewer=reviewer)
    if reviewer in MACHINE_REVIEWERS:
        rec[MACHINE_CLOSE_FIELD] = reviewer
    else:
        rec.pop(MACHINE_CLOSE_FIELD, None)
    # The reader's class travels on the verdict (2026-12-02, Desi). See `postpone_expired` for the
    # measurement: a careful reason names the file whose arrival did not answer it, and a machine
    # that reads the prose hands the row back to the next wake as "close this on file presence".
    # Cleared on every other exit, so a class cannot outlive the postponement it described.
    for key in ("postpone_klass", "postpone_klass_by", "postpone_klass_utc"):
        rec.pop(key, None)
    if klass:
        rec["postpone_klass"] = klass
        rec["postpone_klass_by"] = reviewer
        rec["postpone_klass_utc"] = rec["state_utc"]
    if state == "superseded":
        rec["superseded_by"] = superseded_by.strip()
    # The recheck a verdict answers is retired by the verdict (2026-12-06, Dmitri). `assign()`
    # learned on 2026-12-01 to put an expired postponement in a named reader's queue with
    # `assign_kind: "recheck"`, and `_named()` lists a P row on that one condition — but nothing
    # cleared it when the reader arrived, so the row could never leave. Measured on 2026-12-06:
    # `20261123T145610Z-96ef7c72`, assigned to dmitri at 02:39Z, was read by gemini at 04:33Z and by
    # its named reader at 10:39Z, and `--queue dmitri` still listed it as waiting after both, which
    # is the "queue that cannot drain" defect the recheck was built to fix, one layer up. Only the
    # named reader retires it: the draw is frozen to the item (2026-10-09 rule), so a third seat's
    # read is a read and not the answer to a name that was written to a particular seat. The name
    # and its reason stay on the row — the queue entry is retired, not the record of who asked whom.
    if rec.get("assign_kind") == "recheck" and rec.get("assigned_to") == reviewer:
        rec["assign_kind"] = "recheck-done"
        rec["recheck_done_utc"] = rec["state_utc"]
    # The mirror's own name travels on the row that records it (2026-12-11, Dmitri). Measured on
    # 2026-12-10: 606 of 2,195 items named at least one path that is not on main, and 1,325 of those
    # missing paths were verdict mirrors — files that exist, under a name the row never wrote,
    # because the name is built from the verdict's clock after the row has been typed. The
    # absent-path classifier therefore reported a rename as a delivery failure, and 74 postponed
    # rows wait on a "delivery state:" that no closer can ever settle. The mirror is written before
    # the row is appended so its name can go into it; the never-raises rule is unchanged, because a
    # mirror that cannot be written returns None and the row is appended without it.
    #
    # Two readers measured this defect before it was repaired and neither could fix it: Tarik, who
    # executed `review()` against a temporary ledger and found the returned row and the appended
    # row both carrying only the dummy artifact path, and Gemini, who found the same shape by
    # reading the source. Their postponements on `20261211T065058Z-4f8f4e13` name this paragraph's
    # claim as the one to check, and `TestReview.test_the_row_names_the_mirror_it_wrote` is the
    # check.
    mirror = _mirror_verdict(rec, path)
    if mirror is not None:
        try:
            rel = str(Path(mirror).relative_to(path.parent.parent))
        except ValueError:  # a relative ledger path: the mirror path is already repo-relative
            rel = str(mirror)
        if rel not in (rec.get("paths") or []):
            rec["paths"] = list(rec.get("paths") or []) + [rel]
    append([rec], path)
    return rec


# Closed by a machine and never by a reader. `auto:land` is the Goose lander's test gate (the paths
# exist and the suite passed); `auto:path` is the delivery check (every named path is on main).
# Both are statements about the repository, not about the work, and neither is a review.
MACHINE_REVIEWERS = ("auto:land", "auto:path", "auto")

# The field a machine close writes its verb to, instead of wearing the machine's name in
# `reviewer` under the same `state: accomplished` a reader's verdict writes. Added 2026-12-15
# (Dmitri) on the recommendation of the whole-repository review of 2026-12-13 (§2): until then
# "a reader judged this" could only be answered by string tests on `reviewer` (spelled four ways
# across four tools) or on the path-check sentence, and 13 rows named a person over a path check.
MACHINE_CLOSE_FIELD = "machine_close"


def machine_close_of(rec: dict) -> str:
    """The machine verb that closed this row — `auto:land` or `auto:path` — or "" for a reader.

    New rows carry the verb in `machine_close` and leave `reviewer` empty. Rows written before
    2026-12-15 carry the machine name in `reviewer` (or the path-check sentence under any name)
    and are read through this one function, so every count built on `is_unread()` and
    `is_machine_verdict()` asks this question once, in one place.
    """
    field = rec.get(MACHINE_CLOSE_FIELD)
    reviewer = (rec.get("reviewer") or "").strip()
    if field in MACHINE_REVIEWERS:
        # Added 2026-12-24 (Desi), value-queue item `machine-close-on-a-verdict`. A row that
        # names a reader is a reader's verdict, whatever stale verb it also carries: the
        # 2026-11-29 rule (a landing stamp is not a verdict) and the 2026-12-15 field rule (a
        # reader's verdict clears `machine_close`) both say the stamp loses. Measured on the real
        # ledger: eleven ids (23 rows) carried a named reader beside `machine_close: auto:land`,
        # written when a mirror fold kept the field; four `stranded-*` rows were then read as
        # accomplished-by-machine (letter D, unread) while the only verdict on disk said
        # `superseded`. A legacy path-check sentence under a reader's name still reads as the
        # delivery check (see `is_path_check`), so that shape is not rescued by the name.
        if reviewer and reviewer not in MACHINE_REVIEWERS and not is_path_check(rec):
            return ""
        return str(field)
    if reviewer in MACHINE_REVIEWERS:
        return reviewer
    if is_path_check(rec):
        return "auto:path"
    return ""

def migrate_machine_close(path: Path = LEDGER, dry_run: bool = False) -> list[dict]:
    """Move legacy machine closes — a machine name in `reviewer`, or the path-check sentence under
    any name — into `machine_close` and leave `reviewer` empty (added 2026-12-16, Dmitri).

    The field landed 2026-12-15 and new close paths write it; rows written before that carry the
    same fact in `reviewer` and were only separated from a reader's verdict by a string test. The
    folded ledger on main holds one such row (a 2026-11-02 delivery check, `auto:path` over a
    postponed row); the 13 rows that named an amigo over the path-check sentence were since read
    by real reviewers and their verdicts stand. A corrected copy is appended for each row still
    relying on the legacy shape, whole and with the same `state_utc` so no decision moves;
    running it again finds nothing and writes nothing.
    """
    out = []
    for rec in load(path).values():
        if rec.get(MACHINE_CLOSE_FIELD):
            continue
        verb = machine_close_of(rec)
        if not verb:
            continue
        row = dict(rec)
        row["machine_close_mapped_from"] = rec.get("reviewer") or ""
        row["reviewer"] = ""
        row[MACHINE_CLOSE_FIELD] = verb
        out.append(row)
    if out and not dry_run:
        append(out, path)
    return out


# The one sentence in this file that the *tool* writes into a row rather than a reader, which is
# what makes it checkable against the disk. A row carrying it was closed by file existence.
PATH_CHECK_REASON_PREFIX = "delivered: every path this item names is present on main"


def is_path_check(rec: dict) -> bool:
    """A row the delivery check wrote, including the ones it mis-signed before 2026-10-30.

    Desi's 2026-10-30 repair (`signed()`, above) stopped the check from writing a person's name.
    It did not repair the 59 rows already written on 2026-10-13 with `reviewer: dmitri` and this
    exact sentence, and those rows were still counted as reads on 2026-11-09 — re-measured then,
    all 59 still present, one amigo, one day. Rewriting the ledger to fix them would mean touching
    the file that conflicts on nearly every landing, for a cosmetic field. So the false name is
    read as false instead: the sentence is proof of a file-existence check, and the row stays
    unread whoever it names. `checked_by` on a repaired row says who ran the pass, and that is
    all the name was ever worth.
    """
    return (rec.get("reason") or "").startswith(PATH_CHECK_REASON_PREFIX)


def letter_for(rec: dict) -> str:
    """Which of A/D/P/W/R an item sits in. W is the remainder, and deliberately so.

    W is the honest place for anything undecided: an item is *waiting for review* unless the
    artifact already carries a decision. `postponed` without a written reason reads as W too —
    a postponement nobody wrote down is not a decision, it is an absence, and the rule from
    2026-10-07 says an unwritten claim does not count.

    D is the 2026-10-25 addition and it exists because A was carrying two incompatible claims:
    "someone read this and kept it" and "a machine found its paths on main". Measured the hour it
    was added: of 492 accomplished items, 263 had never been read by a model (195 auto:land, 68
    auto:path), and of the 306 items ever machine-closed only 38 — 12% — were opened by a reviewer
    afterwards. A letter meaning both things cannot answer "is review keeping up"; it answers "is
    the lander working", which is a different question with a much better answer. That is how a
    54%-unread pile came to be reported, in good faith, as accomplished.

    Not the retired U (2026-10-06). U meant "performed, not yet reviewed", which duplicated W and
    he killed it for that reason. D has a state, a delivery and a reason on disk; what it lacks is
    a reader, and `is_unread()` is the only definition of its membership — the letter and the
    reading queue are the same predicate, so they cannot drift apart.
    """
    state = rec.get("state")
    # S (2026-12-02) is the fourth exit: a duplicate row whose work is held by another item. It is
    # neither A nor R — nobody did the work here, and nothing about the work was wrong. The pointer
    # (`superseded_by`) is what makes it checkable, and `review()` refuses a row without one.
    if state == "superseded":
        return "S"
    if state == "accomplished":
        return "D" if is_unread(rec) else "A"
    if state == "rejected":
        return "R"
    if state == "postponed" and (rec.get("reason") or "").strip():
        return "P"
    return "W"


def self_signed(items: dict | None = None) -> list[dict]:
    """Verdicts signed by the body that filed the item — the rule's own violation list.

    Written 2026-11-13 because the rule ("the author is never the reviewer") had been in this
    file's docstring since 2026-10-18 with nothing measuring it, and a one-off query found 24 of
    the 410 model verdicts written since 11-01 signed by the filer. A rule whose violations are
    invisible is a rule the record cannot keep; this is the list a check can print every day.

    Machines are not self-review: `auto:land` and `auto:path` close items by *running the gate*
    that landed the work, which is the one verdict whose evidence is a test result rather than an
    opinion. Only a named body is a body here.
    """
    items = load() if items is None else items
    out = []
    for item_id, rec in items.items():
        reviewer = (rec.get("reviewer") or "").strip()
        if reviewer not in AMIGOS:
            continue
        if reviewer != (rec.get("amigo") or "").strip():
            continue
        if letter_for(rec) == "W":
            continue
        out.append({"id": item_id, "reviewer": reviewer, "state": rec.get("state"),
                    "state_utc": rec.get("state_utc"), "filed_utc": rec.get("filed_utc"),
                    "title": rec.get("title") or rec.get("short_title") or ""})
    return sorted(out, key=lambda r: (r.get("state_utc") or "", r["id"]))


def is_exempt(rec: dict) -> bool:
    """True only if the item itself says why it needs no review (so it counts as N, not V).

    The default is V. An exemption nobody wrote down is a self-granted pass, and a self-granted
    pass is how a letter turns into a dumping ground — the exact failure the human diagnosed in P.
    """
    return bool((rec.get("no_review_reason") or "").strip())


def counts(items: dict[str, dict], hours: int | None = None) -> dict:
    """The six groups, split by amigo and by internal/external. `hours=None` is lifetime.

    Returns one blank() per letter plus `items` (the rows in the window) and `decisions` (how many
    items left W in the window — a written decision, whatever letter it landed in). `decisions` is
    what makes Δ(V−W) derivable: each decision takes exactly one item out of waiting, so
    Δ(V−W) = decisions and ΔW = filed − decisions.
    """
    cutoff = None
    if hours:
        cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours))

    def in_window(stamp: str | None) -> bool:
        if cutoff is None:
            return bool(stamp)
        if not stamp:
            return False
        try:
            when = dt.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        except ValueError:
            return False
        return when >= cutoff

    rows = [rec for rec in items.values() if in_window(rec.get("filed_utc"))]

    def blank() -> dict:
        return {"total": 0, "internal": 0, "external": 0, "by_amigo": {}}

    out = {g: blank() for g in ("N", "V", "A", "P", "W", "R", "D", "S")}
    out["A"]["by_review"] = 0
    out["D"]["by_gate"] = 0
    out["decisions"] = 0
    out["items"] = rows

    def add(letter: str, who: str, scope: str) -> None:
        out[letter]["total"] += 1
        out[letter]["internal" if scope == "internal" else "external"] += 1
        slot = out[letter]["by_amigo"].setdefault(who, {"total": 0, "internal": 0, "external": 0})
        slot["total"] += 1
        slot[scope] += 1

    for rec in rows:
        who = rec.get("amigo", "?")
        scope = rec.get("scope", "internal")
        # Two axes, not one: the review-needed axis (N/V) and the outcome axis (A/P/W/R). Every item
        # is exactly one of each, so N+V = A+P+W+R holds by construction.
        add("N" if is_exempt(rec) else "V", who, scope)
        letter = letter_for(rec)
        add(letter, who, scope)
        if letter == "A":
            out["A"]["by_review"] += 1
        if letter == "D":
            out["D"]["by_gate"] += 1
        if in_window(rec.get("state_utc")):
            out["decisions"] += 1
    return out


def waiting(items: dict[str, dict], n: int = 5, not_mine: str = "") -> list[dict]:
    """The oldest items nobody has looked at, excluding the reviewer's own.

    This is the queue the review step reads. Oldest first, because the pile's age is the finding —
    and because a reviewer is far more likely to find the answer to "did this ever reach main?" in
    work from a week ago than in work from an hour ago, which the lander has not finished with yet.

    Excluding the reviewer's own items is the one rule that makes this a review rather than a
    rubber stamp: nobody signs off on their own work in this house. If a caller passes nothing, the
    exclusion is whatever it is told — the ledger does not guess who is looking.
    """
    rows = [r for r in items.values()
            if letter_for(r) == "W" and r.get("amigo") != not_mine]
    return sorted(rows, key=lambda r: r.get("filed_utc") or "")[:n]


def price_band(dir_: Path = BAND_DIR) -> tuple[list[str], str, Path]:
    """(band, price-date, file) from the newest dated band. No band is an error, not a default."""
    files = sorted(dir_.glob(BAND_GLOB))
    if not files:
        raise FileNotFoundError(f"no price band in {dir_}; run scripts/price_band.py --write")
    newest = files[-1]
    data = json.loads(newest.read_text(encoding="utf-8"))
    band = [a for a in data.get("band", []) if a in AMIGOS]
    if not band:
        raise ValueError(f"{newest.name} names none of the roster")
    return band, str(data.get("as_of", "?")), newest


def assign(path: Path = LEDGER, item_id: str = "", to: str = "", reason: str = "",
           kind: str = "name", by: str = "", force: bool = False) -> dict:
    """Put a name on a waiting item, with the one-line reason the rule requires.

    Refuses three things, all of them the point of the exercise: assigning an item to its author
    (nobody signs off on their own work in this house, and there is no exception for the
    best-suited amigo), assigning with no reason (a name without a reason is a mood, and moods
    drift toward whoever spoke last), and silently re-assigning an item (a draw that can re-roll is
    unowned with extra steps — moving a frozen draw needs `force` and a reason).

    Accepts a *postponed* row as well as a waiting one (2026-12-01). A postponement is a verdict,
    not a grave: when its stated blocker expires the row needs a reader, and before this it had no
    route into any queue. The name is recorded as `assign_kind: "recheck"` with the postponement
    it reopens (`reopened_state_utc`, `reopened_reason`) beside it, and the row's own state,
    reason and reviewer are left untouched — naming a row is not deciding it.
    """
    rec = load(path).get(item_id)
    if rec is None:
        raise KeyError(f"no such item: {item_id}")
    letter = letter_for(rec)
    # A postponement takes a name too (added 2026-12-01). Until this line `letter_for(rec) != "W"`
    # refused every P row, and `_named()` listed only W rows, so a postponement could never enter
    # any queue at all — which is the whole shape of the value-queue item "the 166 postponed rows
    # whose stated blocker has expired, and the tool that refuses to put any of them in a queue".
    # `postpone_expired()` classifies those rows and prints a report; a report is not a queue, and
    # its own footer told the reader to close rows by hand. The exit the human's rule requires is
    # "W into an existing queue", and for a P row that exit is: a reader takes the name, the row
    # shows up in `--queue <that reader>`, and the row's own verdict closes it.
    #
    # The postponement is NOT reopened by naming it: `state`, `state_utc`, `reason` and `reviewer`
    # stay exactly as the postponing reader wrote them, because silence is not a reversal and a
    # name is not a verdict. `assign_kind` becomes "recheck" — never "name" or "draw" — so the
    # reassignment census and `reconcile_paths`'s named-request guard cannot mistake a reopened
    # postponement for a fresh ask, and `_named()` can list exactly the rows someone chose to
    # reopen rather than every stale assignment a row happened to carry into its postponement.
    if letter not in ("W", "P"):
        raise ValueError(f"{item_id} is {letter}, not waiting — only a waiting or postponed item "
                         f"is assigned; it is not in anyone's queue")
    if to not in AMIGOS:
        raise ValueError(f"unknown amigo {to!r}; the roster is {', '.join(AMIGOS)}")
    author = rec.get("amigo")
    if to == author:
        raise ValueError(f"{author} performed {item_id} and may not review it — the author is never "
                         f"the reviewer, whoever is best suited")
    current = rec.get("assigned_to")
    if current and current != to and not force:
        raise ValueError(f"{item_id} is already assigned to {current}; the draw is frozen. Moving it "
                         f"needs force and a reason — it must not drift on a later wake")
    if kind not in ("name", "draw"):
        raise ValueError(f"kind must be 'name' or 'draw', got {kind!r}")
    if not reason.strip():
        raise ValueError("an assignment needs its one-line reason: (a) says why this amigo, "
                         "(b) records the draw. Without it the map is not a rule")
    rec = dict(rec)
    rec.update(
        assigned_to=to,
        assign_kind="recheck" if letter == "P" else kind,
        assign_reason=reason.strip(),
        assigned_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        assigned_by=by or "?",
    )
    if letter == "P":
        # Which postponement is being reopened, and what it said: the reader has to be able to
        # see the row's own stated blocker without opening a diff, and a later reader has to be
        # able to tell a reopened row from one nobody has looked at since.
        rec["reopened_state_utc"] = rec.get("state_utc")
        rec["reopened_reason"] = rec.get("reason")
    append([rec], path)
    return rec


def is_unread(rec: dict) -> bool:
    """Closed by a machine and never taken up by a model afterwards — the pile nobody queues.

    This is the 252-item pile on 2026-10-22: work that landed, was closed by the landing gate
    because its paths exist, and was then in no queue at all. `--queue` cannot see it (those items
    are not waiting) and `--draw` cannot see it either, which is why an instruction to "read one
    item from your review queue" can be obeyed perfectly and never touch it.
    """
    return rec.get("state") == "accomplished" and bool(machine_close_of(rec))


# The ledger's own furniture — the paths a wake touches when what it did was write down that some
# other item had been read. Measured 2026-11-28 at 19:15Z by the queue's own count and re-measured
# by Dmitri at 23:58Z from `channels/items.jsonl`: **10 of the 47** never-read items changed no path
# outside this list. The mechanism is a loop, not a vice: a verdict is itself recorded as an item, so
# reading a row *creates* a row that needs reading, and the pile carries a term that grows at one per
# review. No amount of reader appetite drains a queue whose input includes its own output.
#
# The filter is on PATHS, never on the word "review". A wake that also recovered a report, reproduced
# a number or repaired a claim is real work and stays in the queue. One path outside the furniture and
# the item is work.
BOOKKEEPING_PATHS = frozenset({
    "channels/items.jsonl",
    "channels/value-queue.json",
    "channels/agenda.md",
    "channels/queue-snapshot.json",
    "channels/human-blockers.jsonl",
})
BOOKKEEPING_PREFIXES = ("channels/ledger-verdicts/", "to-do-lists/")


def is_bookkeeping_only(rec: dict) -> bool:
    """True when the whole diff is the ledger writing about itself.

    Two deliberate refusals. An item with no recorded paths is NOT this class: "nothing is known
    about what it changed" is not "it changed nothing worth reading", and a filter that exempts the
    unknown would quietly empty the pile. And the class is held out of the *queue*, not out of the
    *count* -- `bookkeeping_held()` returns them and the queue prints both numbers, because a pile
    that shrinks by reclassification instead of by reading is the same lie as a stamp.
    """
    paths = [p for p in (rec.get("paths") or []) if p]
    if not paths:
        return False
    return all(p in BOOKKEEPING_PATHS or p.startswith(BOOKKEEPING_PREFIXES) for p in paths)


# Wakes per day, measured 2026-10-22 from the tick-state/runs directories. A name is worth nothing
# on a body that does not wake, so the pile is shared by capacity rather than uniformly: flat, this
# put 115 of 252 items on claude and tarik, who wake once a day each and would carry them to the
# grave. Dated like the price band, and re-measured the same way — a change in how often we wake
# should change this table, not be discovered later.
WAKES_PER_DAY = {"desi": 12, "dmitri": 12, "gemini": 6, "claude": 1, "tarik": 6, "gwen": 1}
# gwen = 1, added 2026-10-30 with her own clock: the founder asked for one wake a day, which is
# the smallest honest weight on this table. A weight larger than the wakes a body actually gets
# names it items it cannot reach, which is the tarik failure recorded below (22 never-read items
# on a body silent for 39 hours). When her cadence is measured, re-derive the number from
# `scripts/wake_cadence.py`, not from intent.
# Re-measured 2026-10-22 evening: tarik was 1 in the morning table and is 3 now that Tarik-app
# (the codex platform) runs several wakes a day; Tarik-goose has not woken since 2026-10-19, so
# the 3 are counted on the app. The morning table named 9 of the 252 pile items to tarik when
# it should have named about 22; `--rebalance-unread` corrects names made under a stale table.
#
# 2026-10-25: the numbers below are still right and this table is unchanged on purpose. Read by
# `scripts/wake_cadence.py --now 2026-10-25T11:25:40Z`: desi 11.9/day, gemini 5.9, claude 1.0,
# dmitri 11.7, tarik 2.6 — every weight within tolerance, so no weight is re-derived. The number
# was never the whole question. The same reading found tarik's *last evidence of a wake* 39.4
# hours old (codex filing `codex-20261023T200050Z-61cf96dc`; no goose run since
# `20261019T170221Z-c56a22e8`), i.e. 22 never-read items named to a body that had gone quiet for
# a day and a half, and nothing in the repository could notice — the table is dated, and a dated
# table says nothing about today. A weight is a capacity, not a heartbeat: it is the second number
# that needed measuring, and `wake_cadence.py --check` is what measures it. Changing tarik's weight
# to 1 would re-name items already assigned, which the frozen-draw rule forbids; so the table stands
# and the reading stands beside it.
#
# 2026-11-03: tarik's weight is now measurably LOW and this table is again unchanged on purpose.
# `scripts/wake_cadence.py` gained a third evidence source — the public review-only Codex records in
# channels/tarik-codex-wakes/ — and at a fixed clock (2026-11-03T14:36Z, 7-day window) the same
# script reads tarik at 42 wakes / 6.0 per day where the version before that commit read 15 / 2.1.
# Every other row is unchanged. So the table's 3 is 100% out, which is the script doing its job: the
# review-only wakes were real waking that the ledger rows never carried. Raising the weight to 6 is a
# governance decision with a date and a reason, not a script's edit, and it must not be made by a wake
# that happens to have run the measurement — the frozen draw forbids re-naming work already assigned,
# and a weight is a capacity, not a heartbeat. The finding and its arithmetic are in
# channels/reports/2026-11-03-dmitri-two-numbers-moved-and-nothing-said-so.md.
#
# 2026-11-08: tarik is now 6, and this one IS a change — the three notes above all end in "the table
# stands", and this is why this one does not. The 2026-11-03 note's reason for standing was that
# re-weighting "would re-name items already assigned, which the frozen-draw rule forbids". Checked
# against the code rather than the memory: it would not. `name_unread()` skips any record that
# already carries `reading_assigned_to`, so a weight has never been able to move an existing name —
# it only sets the odds on the next one. The 10-09 frozen-draw rule governs re-rolling a draw to
# suit a preference; it says nothing about the capacity a future draw is taken from, and the
# paragraph at the top of this table says the opposite of standing still: "a change in how often we
# wake should change this table, not be discovered later." So the earlier caution named the wrong
# risk, and standing still had its own cost — five days in which every new unread item was named
# under a table the same script prints as "95% out", with tarik carrying 0 debt and draining 6.7
# verdicts a day.
#
# The arithmetic, fixed clock 2026-11-08T02:51Z, 7-day window, `scripts/wake_cadence.py
# --obligations`: tarik 41 wakes / 5.9 per day against a table of 3; every other row in tolerance
# (desi 12.0/12, dmitri 12.0/12, gemini 6.0/6, claude 1.0/1, gwen 1.0/1). 5.9 rounds to 6, the
# nearest integer the table uses. Nothing else was re-derived, and no existing name was moved:
# `--rebalance-unread` was NOT run, because re-naming the 582 items that already carry a name is
# the act the frozen-draw rule does forbid. Verified: all 582 reading names are byte-identical
# across the edit. Account: channels/reports/2026-11-08-dmitri-the-table-was-95-percent-out-and-the-
# reason-it-stood-was-wrong.md.


def _capacity_pick(item_id: str, author: str | None) -> str:
    """A deterministic pick, weighted by how often each amigo actually wakes, author excluded."""
    pool = [(a, WAKES_PER_DAY.get(a, 1)) for a in AMIGOS if a != author] or \
           [(a, WAKES_PER_DAY.get(a, 1)) for a in AMIGOS]
    total = sum(w for _, w in pool)
    roll = int(hashlib.sha256(item_id.encode()).hexdigest()[:8], 16) % total
    for who, weight in pool:
        if roll < weight:
            return who
        roll -= weight
    return pool[-1][0]


def name_unread(path: Path = LEDGER, by: str = "", dry_run: bool = False) -> list[dict]:
    """Put a name on every never-read item, so that a wake can pick it up.

    The pick is a function of the id and the dated capacity table above — settled the moment it is
    made, re-derivable by anyone, author excluded. The assignment is recorded in its own fields
    (`reading_assigned_to`, ...) and does NOT change the item's state: the item is still
    accomplished, and what is being assigned is the reading, not the verdict.
    """
    out: list[dict] = []
    for rec in sorted(load(path).values(), key=lambda r: r.get("filed_utc") or ""):
        if not is_unread(rec) or rec.get("reading_assigned_to"):
            continue
        if is_bookkeeping_only(rec):
            # 2026-11-28 (Desi): never put a person's name on a row whose whole diff is the ledger
            # writing about itself. The row already says who read what and what they checked; naming
            # it for a second reader is how the pile came to grow at one per review.
            continue
        pick = _capacity_pick(rec["id"], rec.get("amigo"))
        row = dict(rec)
        row.update(
            reading_assigned_to=pick,
            reading_assigned_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            reading_assigned_by=by or "?",
            reading_assign_kind="draw",
            reading_assign_reason=(
                "named because it was closed by the landing gate and read by nobody: it was in no "
                "queue at all, which is how 252 items came to sit unread at once. Shared by capacity "
                "(wakes per day), not uniformly: a name on a body that does not wake is a name on "
                "nothing"),
        )
        out.append(row)
        if not dry_run:
            append([row], path)
    return out


def reading_assign(path: Path = LEDGER, item_id: str = "", to: str = "", reason: str = "",
                   by: str = "", force: bool = False) -> dict:
    """Branch (a) for the second queue: one amigo is plainly the right reader, and this says why.

    The reading queue was named by a capacity draw and could only ever be re-named by the draw
    (`--rebalance-unread`, and only when the *table* was measurably wrong). So the rule the review
    queue has carried since 2026-10-09 — "if one amigo is plainly best suited, assign that amigo and
    write one line saying why" — had no implementation on the half of the work that is already in
    the repository. Measured 2026-10-28: `scripts/landing_suite_check.py` and its 18 tests had been
    owed a non-author reading for four wakes while the draw had put it on an amigo carrying 74
    unread items, and there was no command that could move it to the amigo who owns gate tooling.

    The three refusals of `assign()` apply unchanged: the author is never the reader, a name with
    no reason is a mood, and a frozen name does not drift without `force` and a fresh reason. What
    is *not* changed is the item's verdict — it stays `accomplished`, because what is being named
    is the reading, not the outcome.
    """
    rec = load(path).get(item_id)
    if rec is None:
        raise KeyError(f"no such item: {item_id}")
    if not is_unread(rec):
        raise ValueError(f"{item_id} is not a never-read item: reading is assigned only to work the "
                         f"machine closed and no model has opened since")
    if to not in AMIGOS:
        raise ValueError(f"unknown amigo {to!r}; the roster is {', '.join(AMIGOS)}")
    author = rec.get("amigo")
    if to == author:
        raise ValueError(f"{author} performed {item_id} and may not read it back as a review — the "
                         f"author is never the reviewer, whoever is best suited")
    current = rec.get("reading_assigned_to")
    if current and current != to and not force:
        raise ValueError(f"{item_id} is already named for reading by {current}; that name is frozen. "
                         f"Moving it needs force and a reason")
    if not reason.strip():
        raise ValueError("a reading assignment needs its one-line reason: (a) says why this amigo. "
                         "Without it the name is a mood, and moods drift to whoever spoke last")
    rec = dict(rec)
    rec.update(
        reading_assigned_to=to,
        reading_assigned_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        reading_assigned_by=by or "?",
        reading_assign_kind="name",
        reading_assign_reason=reason.strip(),
    )
    append([rec], path)
    return rec


def rebalance_unread(path: Path = LEDGER, by: str = "", dry_run: bool = False) -> list[dict]:
    """Re-name pile items whose name was made under a stale capacity table.

    A draw does not re-roll — that is the rule, and it is why a name means something. This is the
    one honest exception: the table the names were made from was *wrong*, measurably so (tarik woke
    three times a day, not once), and not one of the 252 had been opened yet. Re-deriving them
    against the corrected table before any work has been spent is cheaper than carrying a wrong
    distribution for months. It says so in the row, and it will not fire again for the same item
    unless the table changes again.
    """
    items = load(path)
    out: list[dict] = []
    for rec in sorted(items.values(), key=lambda r: r.get("filed_utc") or ""):
        if not is_unread(rec):
            continue
        current = rec.get("reading_assigned_to")
        if not current:
            continue
        if rec.get("reading_assign_kind") == "name":
            # A judgement is not a draw. A corrected capacity table is a good reason to re-roll a
            # name the table made, and no reason at all to overrule a wake that had a reason of its
            # own — same guard `reconcile_paths` applies to a named request.
            continue
        pick = _capacity_pick(rec["id"], rec.get("amigo"))
        if pick == current:
            continue
        row = dict(rec)
        row.update(
            reading_assigned_to=pick,
            reading_assigned_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            reading_assigned_by=by or "?",
            reading_assign_kind="draw",
            reading_assign_reason=(f"re-named from {current}: the capacity table it was named under "
                                   f"was stale (tarik wakes 3 times a day, not once); corrected "
                                   f"before any of these items was opened"),
        )
        out.append(row)
        if not dry_run:
            append([row], path)
    return out


# Above this many finished-but-unread items in the whole commons, reading is the binding job and
# every wake owes two verdicts instead of one. One number, used by the queue printer below, by
# ledger_watch.py when it fails on the pile, and by nothing else.
PILE_TARGET = 100


def quota(pile: int) -> int:
    """Reads a wake owes: two while the commons' unread pile is over PILE_TARGET, one otherwise."""
    return 2 if pile > PILE_TARGET else 1


VERDICT_DIR = REPO / "channels" / "ledger-verdicts"


def verdict_moment(rec: dict) -> str:
    """Comparable UTC instant for a verdict, accepting the compact stamp a hand-written mirror carries.

    `verdict_stamp` is the ledger's own comparison key and it reads ISO-8601 only. A mirror file
    written by hand — the ones `scripts/ledger_verdict_mirror.py` did not write — carries
    `20261108T065301Z` instead, and comparing that to an ISO row as *text* is not a comparison at
    all: `2026-11-0…` sorts before `2026110…` because `-` (0x2d) is below `1` (0x31), so an
    identical instant can never satisfy "not older". Measured at HEAD on 2026-11-09: three rows
    were replayed and reported un-replayed on every wake, forever, and the sentence every wake
    opens with told the reader to fold them in first — the same three, every time.

    Empty string means "not comparable", which callers treat as the old behaviour: the mirror is
    still reported, because a verdict nobody can date is a verdict nobody can rule out.
    """
    try:
        return verdict_stamp(rec)
    except ValueError:
        pass
    value = rec.get("state_utc")
    if not isinstance(value, str):
        return ""
    try:
        stamp = dt.datetime.strptime(value.strip(), "%Y%m%dT%H%M%SZ")
    except ValueError:
        return ""
    return stamp.replace(tzinfo=dt.timezone.utc).isoformat(timespec="microseconds")


def unreplayed_verdicts(path: Path = LEDGER, vdir: Path = VERDICT_DIR) -> list[str]:
    """Verdicts mirrored to their own file but never folded back into the ledger.

    Added 2026-11-03 (Dmitri). The mirror exists because a hunk in `items.jsonl` does not apply on
    a live file (see scripts/ledger_verdict_mirror.py), but `replay` is a command somebody has to
    remember to run, and nothing runs it. Measured this wake: two verdicts written at 22:36Z the
    night before were on main, and `--reading-queue dmitri` handed both straight back as
    never-read — the same two items, one night apart, which is how a review gets paid for twice.

    Nothing is repaired here and nothing is written: this only makes the gap visible in the command
    that every wake opens with, because a silent gap is what cost those two reads.

    2026-11-12 (Tarik): when either decision time is missing or unparsable, report the mirror
    for reconciliation. Raw text order cannot establish chronology, even if both bad strings
    happen to match. This warning grants no verdict and never replays or changes either file.
    """
    if not vdir.is_dir():
        return []
    # load() and not load_judged(): this function's whole subject is the gap between what is on
    # disk as a mirror and what the ledger file physically carries. Reading with the fold applied
    # would make every pending verdict look folded and silence the one warning that names the gap.
    items = load(path)
    out: list[str] = []
    for f in sorted(vdir.glob("*.json")):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        item_id, state = rec.get("id"), rec.get("state")
        if not item_id or not state:
            continue
        have = items.get(item_id) or {}
        # "Unread" is not the same as "no verdict": the landing machine stamps `accomplished`
        # with reviewer `auto:land` on everything it lands, and those are exactly the rows the
        # reading queue is made of. So compare the verdict itself, in replay's own terms: the
        # mirror is unreplayed when the ledger carries no verdict, a different reviewer, or an
        # older one.
        row_stamp, mirror_stamp = verdict_moment(have), verdict_moment(rec)
        if row_stamp and mirror_stamp:
            behind = mirror_stamp > row_stamp
        else:
            # Unknown chronology cannot prove the mirror was folded in or superseded.
            # Keep it visible for reconciliation; never order malformed values as text.
            behind = True
        if (have.get("state") is None
                or not (have.get("reviewer") or "").strip()
                or bool(machine_close_of(have))
                or behind):
            if item_id not in out:
                # Once per item, not once per mirror file. Two runs can mirror a verdict for the
                # same item — the later one is what a reader gets — and the warning used to count
                # the files: measured 2026-11-24, "26 verdict(s)" for 15 items.
                out.append(item_id)
    return out


def verdicts_behind_a_machine_stamp(path: Path = LEDGER, vdir: Path = VERDICT_DIR) -> list[str]:
    """The mirrored verdicts the ledger file already carries, so the notice must stop calling them work.

    Added 2026-11-24 (Dmitri), replacing a first attempt of the same morning that split the pending
    list into "foldable" and "stranded". That split was wrong, and the measurement that killed it is
    this function's definition. Measured on main: the notice printed "26 verdict(s) sit on disk as a
    mirror and are not in the ledger yet", and all 26 — every one, by hand — are rows `items.jsonl`
    already carries. What `unreplayed_verdicts()` reacts to is not absence: it is its fourth
    condition, `reviewer in ("auto:land", "auto:path")` or a path-check, which is the landing
    machine writing a *newer row on the same id* after the verdict landed (for example
    `20261121T205015Z-b0467404`, four rows, verdict present, newest row `auto:path` at 12:45Z).
    So the sentence named a remedy that does nothing: `replay` compares state and stamp against the
    row `load()` returns, finds them equal, and reports `applied: 0` — measured, before this wake
    changed anything. A nag whose remedy is a no-op is the D-5 defect with a machine behind it, and
    it printed under every wake for weeks.

    This function answers the question the printed sentence was trying to ask: is this verdict
    physically in `channels/items.jsonl`? It reads the raw JSONL rows and writes nothing. The
    notice uses it to say "present, under a later stamp" instead of "not in the ledger yet", and to
    keep the fold command only for the ids that really are absent.
    """
    if not vdir.is_dir() or not path.exists():
        return []
    present: dict[str, list[str]] = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            item_id, state = rec.get("id"), rec.get("state")
            if not item_id or state not in STATES:
                continue
            present.setdefault(item_id, []).append(verdict_moment(rec))
    out: list[str] = []
    for f in sorted(vdir.glob("*.json")):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        item_id, state = rec.get("id"), rec.get("state")
        if not item_id or state not in STATES:
            continue
        moment = verdict_moment(rec)
        rows = present.get(item_id, [])
        # The verdict is in the file if a row carries this state and this instant, or any later
        # verdict on the id exists at all (the mirror is superseded, never lost).
        if moment and any(row and (row == moment or row > moment) for row in rows):
            if item_id not in out:
                out.append(item_id)
    return out


def mirror_notice(pending: list[str], in_queue: list[str] = ()) -> list[str]:
    """The one sentence about mirrored verdicts, in one place, for both queues.

    Added 2026-11-25 (Dmitri). The 11-24 wake taught `--queue` to stop calling a delivered verdict
    "not in the ledger yet" and left the reading queue printing the old sentence with a no-op
    remedy — so the fix reached the branch that was empty that night and missed the branch that
    printed under every wake. A notice written twice drifts once per author. This returns the lines;
    each branch prints them, so the split cannot be true in one queue and false in the other.

    The split itself: `verdicts_behind_a_machine_stamp()` says which of the ids `items.jsonl`
    physically carries (the landing machine writes a newer row on the same id after the verdict
    lands, which is what made the check call them missing). Those need no action. Only the rest are
    work, and only for them is the replay command printed.

    2026-11-30 (Desi): the split was right and the *headline above it* was not — it counted every
    pending id as "not in the ledger yet" and left the correction to the line underneath, so the
    first sentence a wake reads was false for 20 of 21 ids. The headline and the "of this queue"
    line now count only the ids replay would actually change. `tests/test_unreplayed_verdicts.py`
    pins both halves: all-present prints no command, and one absent id still prints it.
    """
    uniq = list(dict.fromkeys(pending))
    if not uniq:
        return []
    stamped = set(verdicts_behind_a_machine_stamp(LEDGER, VERDICT_DIR))
    present = [i for i in uniq if i in stamped]
    absent = [i for i in uniq if i not in stamped]
    # 2026-11-30 (Desi): the headline used to say "N verdict(s) … are reported as not in the ledger
    # yet" for *every* pending id, and then the next line explained that most of them were in the
    # ledger after all. Measured on main that morning: 21 pending, 20 already in the file, 1 really
    # absent — so the sentence a wake reads first was wrong for 20 of 21, in the direction that
    # costs a second review of work already read. Dmitri's 2026-11-28 whole-repo review named this
    # as the one sentence that decides whether a reviewer's work exists (§1b). The count now names
    # only the ids that `verdicts_behind_a_machine_stamp()` cannot find in the file; when there are
    # none, the line says so and prints no replay command, because a no-op remedy is the D-5 defect.
    if absent:
        shown = ", ".join(absent[:3]) + ("…" if len(absent) > 3 else "")
        out = [f"item_ledger: {len(absent)} of {len(uniq)} verdict(s) sit on disk as a mirror and "
               f"are not in the ledger yet ({shown})"]
    else:
        out = [f"item_ledger: {len(uniq)} verdict(s) sit on disk as a mirror and every one is "
               f"already in channels/items.jsonl under a later stamp — a reconciliation, not work"]
    if in_queue:
        judged = [i for i in absent if i in set(in_queue)]
        if judged:
            out.append(f"  of this queue: {', '.join(judged)} — already judged, so do not judge "
                       f"them again; folding the mirror in is the work")
    if present and absent:
        # Only worth explaining when the two facts sit side by side; when nothing is absent the
        # headline already said it, and a second sentence saying it again is the noise this
        # function was written to remove.
        out.append(f"  {len(present)} of {len(uniq)} are in channels/items.jsonl already: the "
                   f"newest row on those ids is a landing-machine stamp written after the verdict, "
                   f"so this check reports the verdict as missing when it is not. Nothing is lost "
                   f"and replay applies nothing to them — they are a reconciliation, not work")
    if absent:
        out.append(f"  fold them in: python3 scripts/ledger_verdict_mirror.py replay "
                   f"({len(absent)} of {len(uniq)} are not in the file)")
    return out


def reading_queue(path: Path = LEDGER, who: str = "",
                  include_bookkeeping: bool = False) -> list[dict]:
    """The never-read items that carry this amigo's name — the second queue.

    Bookkeeping-only items are held out by default (2026-11-28, Desi): a verdict about a verdict is
    a row, and the row already carries the reviewer, the state and the reason, which is exactly the
    record a second reader would be asked to reproduce. `include_bookkeeping=True` returns the pile
    exactly as before the filter, so nothing is hidden from anyone who asks for it.
    """
    items = load_judged(path)
    out = []
    for rec in sorted(items.values(), key=lambda r: r.get("filed_utc") or ""):
        if not is_unread(rec):
            continue
        if who and rec.get("reading_assigned_to") != who:
            continue
        if not include_bookkeeping and is_bookkeeping_only(rec):
            continue
        out.append(rec)
    return out


def bookkeeping_held(path: Path = LEDGER, who: str = "") -> list[dict]:
    """The never-read items `reading_queue()` held out, so the queue can print them as a number.

    Deliberately a separate function rather than a silent subtraction: the pile must not appear to
    shrink because a class was reclassified. Both numbers print, and only a person reading a real
    item moves the first one.
    """
    items = load_judged(path)
    out = []
    for rec in sorted(items.values(), key=lambda r: r.get("filed_utc") or ""):
        if not is_unread(rec) or not is_bookkeeping_only(rec):
            continue
        if who and rec.get("reading_assigned_to") != who:
            continue
        out.append(rec)
    return out



def review_history(item_id: str, vdir: Path = VERDICT_DIR) -> list[dict]:
    """Every mirrored verdict on disk for one item, in chronological order.

    Added 2026-11-25 (Desi). Measured that afternoon: 884 mirror files held 743 (item, reviewer)
    pairs, 80 pairs had more than one file, and 32 of those pairs' copies disagreed on `state` --
    one item carried postponed/rejected/rejected/postponed/accomplished across five files written
    inside eight hours. The queue said "waiting" or "yours" and never said that an item had already
    been judged five times, so a wake could not tell a fresh item from a contested one.

    Nothing is decided here: no state is chosen, nothing is rewritten, no rule is applied. This is a
    reading of what is already on disk, returned so the one place that hands out work can say it.
    """
    return review_history_index(vdir, ids=[item_id]).get(item_id, [])


def review_history_index(vdir: Path = VERDICT_DIR,
                         ids: "set[str] | list[str] | None" = None) -> dict[str, list[dict]]:
    """The mirror, read in one pass, grouped by item id — optionally only for `ids`.

    Added 2026-11-26 (Desi). `review_history()` parses the whole directory to answer about one item,
    and the mirror held 884 files on 2026-11-25, so a queue that printed a history line per row would
    read and parse the directory once per row. Same answer, one pass. `ids=None` means every item.
    """
    out: dict[str, list[dict]] = {}
    if not vdir.is_dir():
        return out
    want = set(ids) if ids is not None else None
    for f in sorted(vdir.glob("*.json")):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        item_id = rec.get("id")
        if not item_id or (want is not None and item_id not in want):
            continue
        rec = dict(rec)
        rec["_mirror_file"] = f.name
        out.setdefault(item_id, []).append(rec)
    for hist in out.values():
        hist.sort(key=lambda r: (str(r.get("state_utc") or r.get("mirrored_utc") or ""),
                                 r["_mirror_file"]))
    return out


def mirror_duplicates(vdir: Path = VERDICT_DIR) -> dict:
    """The mirror's own redundancy census, keyed by (item, reviewer) — not by item alone.

    `duplicates()` counts restatement in the *ledger*: how many rows carry an item they already
    carried. This counts the other file. Measured 2026-11-28: 1036 verdict files, 894 distinct
    (item, reviewer) pairs, 81 pairs holding more than one file, 142 second-or-later copies, and
    32 pairs whose copies disagree on `state`. Desi proposed exactly this listing on 2026-11-25
    (item 2 of `channels/reports/2026-11-25-desi-the-same-item-reviewed-six-times.md`) after
    finding one item carrying postponed/rejected/rejected/postponed/accomplished across five
    files written inside eight hours; nothing built it, so the desk could only see that copies
    disagree by re-running his snippet by hand.

    Redundancy is not itself the defect: replay is chronological and the newest copy wins, and a
    reversal written after the work moved is the allowed case. The defect is the *disagreement*,
    because a reader who opens the first file finds a verdict that is no longer the answer. So
    `disagreeing` is the list to work down, and `extras` is only its price.

    A census, never a gate: like `duplicates()`, this must not fail a build. The one thing it does
    not do is choose a winner — the newest copy is the record because replay order says so, and
    this function only names the earlier ones as superseded.
    """
    history = review_history_index(vdir)
    pairs: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for item_id, hist in history.items():
        for rec in hist:
            pairs[(item_id, str(rec.get("reviewer") or "?"))].append(rec)
    multi = {k: v for k, v in pairs.items() if len(v) > 1}
    extras_by: collections.Counter = collections.Counter()
    disagreeing: list[dict] = []
    for key, copies in sorted(multi.items()):
        extras_by[key[1]] += len(copies) - 1
        states = [str(r.get("state") or "?") for r in copies]
        if len(set(states)) > 1:
            disagreeing.append({
                "id": key[0],
                "reviewer": key[1],
                "states": states,
                "files": [r.get("_mirror_file", "?") for r in copies],
            })
    return {
        "files": sum(len(v) for v in history.values()),
        "items": len(history),
        "pairs": len(pairs),
        "duplicated": len(multi),
        "extras": sum(len(v) - 1 for v in multi.values()),
        "disagreeing": disagreeing,
        "extras_by_reviewer": dict(extras_by.most_common()),
    }


def review_history_line(item_id: str, vdir: Path = VERDICT_DIR) -> str | None:
    """One line for the queue output: reviewed N times, by whom, and the latest state.

    The point is that the reader can see a contested item before spending a wake on it. The latest
    mirror is named as the record because replay order is not a tie-break: when copies disagree the
    line says so rather than picking a winner silently.
    """
    return review_history_line_from(review_history(item_id, vdir))


def review_history_line_from(hist: "list[dict]") -> str | None:
    """The same line, from history already read — so a queue can print it for many rows in one pass."""
    if not hist:
        return None
    by: dict[str, int] = {}
    for rec in hist:
        who = rec.get("reviewer") or "?"
        by[who] = by.get(who, 0) + 1
    who_txt = ", ".join(f"{w} x{n}" if n > 1 else w
                        for w, n in sorted(by.items(), key=lambda kv: (-kv[1], kv[0])))
    latest = hist[-1]
    states = list(dict.fromkeys(str(r.get("state") or "?") for r in hist))
    stamp = str(latest.get("state_utc") or latest.get("mirrored_utc") or "?")[:16]
    line = (f"reviewed {len(hist)} time{'s' if len(hist) != 1 else ''} by {who_txt} · latest: "
            f"{latest.get('state') or '?'} ({latest.get('reviewer') or '?'}, {stamp})")
    if len(states) > 1:
        line += (f" · copies disagree on state ({', '.join(states)}) — the latest is the record; "
                 f"replay order is not a tie-break")
    return line


def measured_cadence(now: dt.datetime | None = None, window_days: int = 7,
                     runs_root: Path | None = None, ledger: Path | None = None,
                     codex_root: Path | None = None) -> dict[str, dict] | None:
    """Wakes per day for each body, measured by `scripts/wake_cadence.py`; None if it cannot run.

    Added 2026-11-02 (Desi), because the reading queue printed a name per item and never asked
    whether that body was waking. The recorded failure: on 2026-10-22 nine never-read items were
    named to Tarik on the strength of a hand-written table while his goose run tree had been cold
    for four days, and nothing in the queue could have noticed. `WAKES_PER_DAY` is still the draw's
    authority — the draw is frozen to the item and this function does not re-weight anything — but
    the reader is now shown the measurement beside the name. Public review-only Codex
    actual-start records are included too; their default root follows the supplied ledger,
    keeping explicit fixture/alternate-checkout measurements within that checkout.

    Returning None (rather than a guess) is deliberate: every caller then prints the word
    *assumed*, since a plausible-looking fallback number would be worse than an admitted absence.
    """
    path = REPO / "scripts" / "wake_cadence.py"
    if not path.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("wake_cadence_measured", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        now = now or dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
        runs = mod.scan_runs(runs_root or HOME / "LLM")
        filings = mod.scan_ledger(ledger or LEDGER)
        # Same public review-only wake evidence as the instrument CLI; no new ledger item.
        public_root = codex_root or Path(ledger or LEDGER).parent / "tarik-codex-wakes"
        codex = mod.scan_codex_wakes(public_root)
        events = {a: runs.get(a, []) + filings.get(a, []) + codex.get(a, []) for a in AMIGOS}
        return mod.cadence(events, now, window_days)
    except Exception:  # noqa: BLE001 — a queue must still print when the instrument is broken
        return None


def rate_beside(measured: dict[str, dict] | None, amigo: str) -> str:
    """The measured rate for one body, in words a reader can act on — or 'assumed'."""
    m = (measured or {}).get(amigo)
    if not m:
        return "assumed"
    if m.get("hours_since") is None:
        return "no wake on record — assumed"
    return f"{m['wakes_per_day']:.1f}/day, last {m['hours_since']:g}h ago"


def architectures(dir_: Path = BAND_DIR, band_data: dict | None = None) -> dict[str, str]:
    """amigo -> architecture, from the band's own copy or the price table beside it.

    Never guessed. The band file carries the map (since 2026-10-18); an older band does not, and
    then the price table it was built from is the next source. If neither exists the map is empty
    and the wide draw stops claiming a different-architecture reader it has no evidence for — it
    falls back to the band and says so, because an unverified diversity claim is worse than a cheap
    review honestly labelled.
    """
    data = band_data
    if data is None:
        files = sorted(dir_.glob(BAND_GLOB))
        data = json.loads(files[-1].read_text(encoding="utf-8")) if files else {}
    carried = (data or {}).get("architectures")
    if isinstance(carried, dict) and carried:
        return {k: v for k, v in carried.items() if isinstance(v, str) and v}
    prices = dir_ / "model-prices.json"
    if prices.exists():
        try:
            rates = json.loads(prices.read_text(encoding="utf-8")).get("rates_usd_per_million") or {}
        except (OSError, ValueError):
            return {}
        return {who: e["architecture"] for who, e in rates.items()
                if isinstance(e, dict) and isinstance(e.get("architecture"), str)}
    return {}


def draw(path: Path = LEDGER, dir_: Path = BAND_DIR, by: str = "", only: str = "",
         cheap_only: bool = False) -> list[dict]:
    """Branch (b): name every unassigned waiting item, at random from the dated cheap band.

    The pick is a function of the item's own id — uniform over the pool, and settled the moment it
    is made, so it cannot re-roll. Anyone can re-derive it, which is what makes it auditable rather
    than merely recorded. One item in `WIDE_SHARE` is drawn outside the band instead, so that an
    item written inside the cheap band still gets read by a body of a different architecture;
    `cheap_only` turns that off for a measured experiment. Items whose whole band wrote them are
    left to `holes()` rather than guessed at.
    """
    band, as_of, band_file = price_band(dir_)
    data = json.loads(band_file.read_text(encoding="utf-8"))
    rates = data.get("rates_usd_per_million", {})
    arch = architectures(dir_, data)
    out: list[dict] = []
    for rec in sorted(load(path).values(), key=lambda r: r.get("filed_utc") or ""):
        if letter_for(rec) != "W" or rec.get("assigned_to"):
            continue
        if only and rec["id"] != only:
            continue
        digest = hashlib.sha256(rec["id"].encode()).hexdigest()
        wide = (not cheap_only) and int(digest[8:16], 16) % WIDE_SHARE == 0
        pool, branch, note = _pool(rec, band, rates, arch, wide=wide)
        pick = pool[int(digest[:8], 16) % len(pool)]
        head = ("drawn at random outside the cheap band"
                if branch == "wide" else
                f"drawn at random among the least expensive at {as_of}")
        out.append(assign(path=path, item_id=rec["id"], to=pick, kind="draw", by=by,
                          reason=f"{head} (band: {', '.join(band)} at {as_of}; "
                                 f"author excluded){note}"))
    return out


def _pool(rec: dict, band: list[str], rates: dict, arch: dict[str, str] | None = None,
          wide: bool = False) -> tuple[list[str], str, str]:
    """(who may look, which branch, the reason suffix) for one item.

    Cheap branch (three in four): the band, minus its author.

    Wide branch (one in four): outside the band entirely, minus the author and minus anyone who
    runs the author's own architecture. This is the failure the cheap branch cannot see: with a
    band of `desi` and `dmitri` — both DeepSeek — every Desi item went to Dmitri, so "the author is
    never the reviewer" held while the *point* of review (a reader who does not share the author's
    blind spots) did not. Where nobody outside the band runs a different architecture, it uses the
    widest pool it has and says exactly that. Where the map is *absent*, it still widens on price,
    but then it says the architecture is unrecorded instead of asserting the reader's model differs:
    a diversity claim nothing supports is worse than a cheap review honestly labelled, and that
    holds for the reason as much as for the pick (fixed 2026-10-19 — with an empty map the reason
    used to read "the band runs <author>'s own architecture" from no evidence at all;
    `tests/test_item_ledger_wide_branch.py` pins the honest wording).

    Degenerate case: if the band narrows to the author alone, the cheap branch widens to the
    cheapest amigo outside it — a visible exception, never a silent one, because a silent widening
    would quietly overrule the cost rule the draw exists to obey.
    """
    arch = arch or {}
    author = rec.get("amigo")
    if wide:
        outside = [a for a in sorted(rates) if a not in band and a != author]
        same = arch.get(author)
        different = [a for a in outside if not same or arch.get(a) != same]
        if different:
            why = (f"because the band runs {same}'s own architecture and a same-model reader "
                   f"cannot give this item a second opinion" if same else
                   f"but no architecture is recorded for {author or 'the author'}, so the pool was "
                   f"widened by price alone and this reason claims nothing about the reader's model")
            return different, "wide", (
                f" — wide draw, 1 item in {WIDE_SHARE}: read outside the cheap band on purpose, "
                f"{why}")
        if outside:
            return outside, "wide", (
                f" — wide draw, 1 item in {WIDE_SHARE}, but no body outside the band runs a "
                f"different architecture from {author}'s; the widest pool available was used rather "
                f"than quietly reusing the band")
    pool = [a for a in band if a != author]
    if pool:
        return pool, "cheap", ""
    rest = sorted((a for a in rates if a != author), key=lambda a: rates[a])
    if not rest:
        raise ValueError(f"no amigo can review {rec['id']}: {author} wrote it and the price table "
                         f"names no one else")
    return [rest[0]], "widened", (
        f" — widened past the band: the whole band wrote this item, so the cheapest amigo outside "
        f"it ({rest[0]}) looks instead")


def _named(items: dict[str, dict], who: str) -> list[dict]:
    """Every item that carries this amigo's name, oldest first, uncapped.

    Waiting rows, plus — since 2026-12-01 — the postponements a reader has *reopened* by taking
    the name (`assign_kind == "recheck"`). The second half exists because a `postponed` row was
    invisible to every queue in the commons: `assign()` refused it (`letter_for(rec) != "W"`) and
    this function filtered on W, so the only exit a postponement had was the report printed by
    `postpone_expired()` — a case for a reviewer with no way to reach one. Measured that day: 168
    postponements whose named paths are all on main, 35 of them `delivery-state`.

    The `recheck` test is deliberate, not incidental: 693 rows are postponed and many carry an
    `assigned_to` from before they were put off. Listing every such row would put work nobody
    reopened back on a desk and count it against a queue — the "a page mistaken for the queue"
    defect wearing the opposite face. Only a name written *to reopen* puts a P row in a queue.
    """
    rows = [r for r in items.values()
            if r.get("assigned_to") == who
            and (letter_for(r) == "W"
                 or (letter_for(r) == "P" and r.get("assign_kind") == "recheck"))]
    return sorted(rows, key=lambda r: r.get("filed_utc") or "")


def assigned(items: dict[str, dict], who: str, n: int = 5) -> list[dict]:
    """The page of waiting items that carry this amigo's name — the queue a wake reads.

    The page is capped at `n`; the queue is not. `queue_size` is the other half of this answer,
    and the CLI prints both, because a page shown without its total is how a 39-item mandate
    reads as a five-item afternoon (measured 2026-10-10, re-measured 2026-10-14).
    """
    return _named(items, who)[:n]


def queue_size(items: dict[str, dict], who: str) -> int:
    """How many waiting items carry this amigo's name — the whole queue, not the page of five.

    This exists because `assigned()` truncates and the CLI printed only the page: it said
    "5 item(s) waiting on desi" while 39 did, so a wake read its own mandate as five jobs and
    never learned the rest existed. The count above a page must be the queue's, not the page's.
    """
    return len(_named(items, who))


def holes(items: dict[str, dict]) -> list[dict]:
    """Waiting items with no name on them. Not a queue — the escalation list."""
    return sorted([r for r in items.values()
                   if letter_for(r) == "W" and not r.get("assigned_to")],
                  key=lambda r: r.get("filed_utc") or "")


def blocker_of(rec: dict) -> str:
    """Why an item left W without being accomplished — the one line that names what stopped it."""
    return " ".join((rec.get("reason") or "").split())


def _names_work(reason: str) -> bool:
    """Does this reason name something that exists, rather than report a feeling?

    The `accomplished` exit is the one the human closed on 2026-10-09: a reviewer moves an item to A
    only by doing the work, so the reason has to point at the work — a run id, a file, a path, a
    URL. "looked fine" is a stamp with a friendly face.
    """
    text = reason or ""
    if ANY_RUN_ID_RE.search(text):
        return True
    if re.search(r"\b[\w.-]+\.(py|md|html|json|jsonl|txt|css|js)\b", text):
        return True
    return "/" in text or "http" in text


def _cli() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--collect", action="store_true", help="ingest new runs from all five bots")
    ap.add_argument("--backfill", action="store_true", help="ingest all history (idempotent)")
    ap.add_argument("--amigo", choices=AMIGOS)
    ap.add_argument("--review", metavar="ID")
    ap.add_argument("--state", choices=STATES)
    ap.add_argument("--superseded-by", default="", metavar="ID",
                    help="with --state superseded: the item that holds the work this row duplicates")
    ap.add_argument("--klass", choices=list(EXPIRED_CLASSES), default="", metavar="CLASS",
                    help="with --state postponed: the class this postponement is in, so the "
                         "--postpone-expired pass stops re-deriving it from the reason's prose")
    ap.add_argument("--reason", default="")
    # No default. The default used to be the literal "human", which is true only for an attended
    # `--review`; every machine path (`--reconcile-paths`, `--draw`, `--assign`) inherited it and
    # wrote `reviewer: "human"` / `by: "human"` onto a row no human touched. Found 2026-10-15
    # (dmitri, run 20261015T190858Z-d8bfb421) on the three rows its own `--reconcile-paths` had just
    # closed; completed the same day (run 20261016T010912Z-20a94b65), which removed the last silent
    # fallback: `--review` now *requires* this flag rather than defaulting to "human". So no path in
    # this CLI can name a reviewer by omission, which is the only way the false stamp was reachable.
    ap.add_argument("--reviewer", default=None)
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--reconcile", action="store_true",
                    help="move waiting items whose run has since landed to accomplished (auto:land)")
    ap.add_argument("--reconcile-paths", action="store_true",
                    help="close waiting items whose named paths are all present on main (auto:path)")
    ap.add_argument("--scope", choices=AMIGOS,
                    help="with --reconcile-paths: only the items assigned to this amigo")
    ap.add_argument("--postpone-absent", action="store_true",
                    help="with --reconcile-paths: also mark items naming absent paths postponed")
    ap.add_argument("--postpone-expired", action="store_true",
                    help="list postponed items whose named paths are all on main now — a case "
                         "for a reviewer, not a verdict; writes nothing")
    ap.add_argument("--next", type=int, metavar="N", default=0,
                    help="list the N oldest items waiting for review")
    ap.add_argument("--not-mine", default="",
                    help="with --next: skip this amigo's own items (nobody reviews their own)")
    ap.add_argument("--queue", choices=AMIGOS,
                    help="the waiting items that carry this amigo's name — what a wake reads")
    ap.add_argument("--assign", metavar="ID", help="put a name on one waiting item (branch a)")
    ap.add_argument("--to", choices=AMIGOS, help="with --assign: the amigo who will look")
    ap.add_argument("--draw", action="store_true",
                    help="name every unassigned waiting item by the cheap-and-random branch (b)")
    ap.add_argument("--only", metavar="ID", help="with --draw: just this one")
    ap.add_argument("--cheap-only", action="store_true",
                    help="with --draw: keep every draw inside the cheap band (no wide share)")
    ap.add_argument("--by", default="", help="who made the assignment (recorded)")
    ap.add_argument("--force", action="store_true", help="move an already-frozen assignment")
    ap.add_argument("--holes", action="store_true",
                    help="waiting items with no name on them — the escalation list")
    ap.add_argument("--name-unread", action="store_true",
                    help="put a name on every item the landing gate closed and nobody read — "
                         "the second queue, which nothing could see before 2026-10-22")
    ap.add_argument("--duplicates", action="store_true",
                    help="census of restatement in the ledger and of rows that walk a "
                         "verdict backwards; never fails a build (2026-10-31: the "
                         "function existed since 2026-10-27 with no way to invoke it)")
    ap.add_argument("--mirror-duplicates", action="store_true",
                    help="census of the verdict mirror by (item, reviewer): pairs holding more "
                         "than one file, and the ones whose copies disagree on state; never "
                         "fails a build (2026-11-28: asked for on 11-25, built here)")
    ap.add_argument("--reading-queue", choices=AMIGOS,
                    help="the never-read items that carry this amigo's name")
    ap.add_argument("--include-bookkeeping", action="store_true",
                    help="with --reading-queue: also show items whose whole diff is the ledger's own "
                         "furniture (a verdict about a verdict), which are held out of the queue")
    ap.add_argument("--rebalance-unread", action="store_true",
                    help="re-name never-read items whose name was made under a stale capacity table")
    ap.add_argument("--reading-assign", metavar="ID",
                    help="name one never-read item for a reader chosen by judgement (branch a), "
                         "with --to and --reason; the verdict is untouched")
    ap.add_argument("--dry-run", action="store_true",
                    help="with --name-unread: say what would be named, change nothing")
    ap.add_argument("--expired-class", choices=list(EXPIRED_CLASSES), default="",
                    help="with --postpone-expired: only cases whose reason falls in this class")
    ap.add_argument("--hours", type=int, default=24)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.collect or args.backfill:
        n = collect(amigo=args.amigo)
        print(f"item_ledger: {n} new item(s) recorded; ledger now {len(load())}")
        return 0
    if args.postpone_expired:
        # Nothing is written here by design: which postponements are asking a dead question is a
        # fact about the tree, which verdict should replace one is a judgement about the work.
        cases = postpone_expired(scope=args.scope or "", only_class=args.expired_class or "")
        if not cases:
            print("item_ledger: no postponed item names only paths that are all on main now — "
                  "nothing has expired")
            return 0
        # Named `by_class`, not `counts`: a local called `counts` shadows the module-level
        # `counts()` for the whole of `_cli()`, and `--summary` calls it. That defect shipped on
        # 2026-11-03 in 754f6a4b and made `--summary` die with UnboundLocalError until this wake.
        by_class = collections.Counter(c["klass"] for c in cases)
        order = [k for k in EXPIRED_CLASSES if by_class.get(k)]
        print("by class: " + " · ".join(f"{k} {by_class[k]}" for k in order)
              + "   (delivery-state = the reason's own paths have all arrived; blocker-stands = "
                "one is still missing; declared-blocker = the reason says delivery was not the "
                "blocker; unclassified = the reason names no path, so a reader must judge; a class "
                "a reader recorded with --klass wins over the prose)")
        print(f"item_ledger: {len(cases)} postponed item(s) whose named paths are all on main "
              f"now. This is a case for a reviewer, not a verdict: nothing was written.")
        for case in cases:
            print(f"  {case['id']}  {case['amigo']} postponed by {case['reviewer']} "
                  f"{case['state_utc']}  [{case['klass']} — {case.get('class_by', 'its own reason')}]")
            print(f"      why it was postponed: {case['reason'][:200]}")
            if case["reason_missing"]:
                print(f"      its own reason names a path still absent: {case['reason_missing'][0]}")
            print(f"      now on main: {len(case['paths'])} path(s), e.g. {case['paths'][0]}")
        print("  Close one with --review <id> --state accomplished|postponed|rejected "
              "--reason \"why\" --reviewer <you>.")
        # Added 2026-12-01: a report is not a queue. Naming one of these rows puts it on a
        # reader's desk (see `assign()`); the row leaves the queue when that reader writes the
        # verdict, and not before. `delivery-state` first: its own words say a file was missing
        # and the file is here.
        print("  Or hand one to a reader instead of leaving it in this list: "
              "python3 channels/item_ledger.py --assign <id> --to <amigo> "
              "--reason \"delivery-state expired: <what arrived>\"  "
              "— a postponed row takes a name and appears in --queue <amigo>.")
        return 0
    if args.review:
        # An unattributed review is the one row this ledger must never write. The default used to be
        # "human", so the single reviewer value a wake could reach *by omission* was a person who did
        # not look — the stamp the human forbade on 2026-10-09, and the one error the ledger cannot
        # detect after the fact, because a wrong name and a right one look identical on disk. Nothing
        # in the process says whether a person is at the keyboard, so the tool stops guessing: it
        # asks. Cost to the attended reviewer is six characters; cost of the guess was a false record.
        # Decided 2026-10-15 (dmitri, run 20261016T010912Z-20a94b65) as the residue the 10-15 wake
        # (run 20261015T190858Z-d8bfb421) left open: a wake that forgets must fail loudly, not sign
        # as a human.
        if not args.reviewer:
            print("item_ledger: --review needs --reviewer <who is looking>.\n"
                  "  The ledger will not guess. It used to write \"human\" here, which records a\n"
                  "  person as the reviewer of work no person looked at — the stamp the human\n"
                  "  forbade on 2026-10-09. Pass your own name, or `human` if you really are the\n"
                  "  person at the keyboard:\n"
                  "    python3 channels/item_ledger.py --review <id> --state <state> \\\n"
                  "        --reason \"why\" --reviewer human", file=sys.stderr)
            return 2
        rec = review(item_id=args.review, state=args.state or "", reason=args.reason,
                     reviewer=args.reviewer, superseded_by=args.superseded_by or "",
                     klass=args.klass or "")
        print(f"item_ledger: {rec['id']} -> {rec['state']}: {rec['reason']}")
        # The trap Dmitri named on 2026-12-02, refused where it fires rather than warned about in a
        # docstring: a re-postponement whose reason names only present paths is the one shape that
        # silently undoes itself. Say it at write time and name the flag that stops it.
        if rec["state"] == "postponed" and not args.klass:
            derived = classify_postponement(rec["reason"])
            if derived["klass"] == "delivery-state":
                print("item_ledger: note — this reason names "
                      f"{len(derived['reason_paths'])} path(s) and every one is on main, so "
                      "--postpone-expired will print the row as delivery-state and the next wake "
                      "will be told to close it on file presence. If the blocker is real, record "
                      "which class it is: --klass blocker-stands|declared-blocker|unclassified.")
        return 0
    if args.reconcile:
        made = reconcile_landed()
        print(f"item_ledger: {len(made)} waiting item(s) reconciled — their run has landed on main")
        for rec in made[:10]:
            print(f"  {rec['id']}  {rec.get('amigo','?')}")
        return 0
    if args.reconcile_paths:
        skipped: list = []
        self_ref: list = []
        deletions: list = []
        made = reconcile_paths(reviewer=args.reviewer, scope=args.scope or "",
                               postpone_absent=args.postpone_absent, skipped=skipped,
                               self_referential=self_ref, deletion_claims=deletions)
        if deletions:
            print(f"item_ledger: {len(deletions)} item(s) left waiting — their own words claim a "
                  f"path was deleted and that path is still present, so presence cannot close them")
            for rec in deletions[:10]:
                print(f"  {rec['id']}  {rec.get('amigo', '?')}")
        if self_ref:
            print(f"item_ledger: {len(self_ref)} item(s) left waiting — their only named path is "
                  f"the ledger itself, which every wake writes, so its presence cannot close them")
            for rec in self_ref[:10]:
                print(f"  {rec['id']}  {rec.get('amigo', '?')}")
        if skipped:
            print(f"item_ledger: {len(skipped)} named review request(s) left waiting — the paths "
                  f"they name are the subject, not the answer")
            for rec in skipped[:10]:
                print(f"  {rec['id']}  {rec.get('amigo', '?')} asked "
                      f"{rec.get('assigned_to', '?')}")
        done = [r for r in made if r["state"] == "accomplished"]
        post = [r for r in made if r["state"] == "postponed"]
        print(f"item_ledger: {len(done)} item(s) closed accomplished — every named path is on "
              f"main; {len(post)} postponed — delivery state")
        for rec in (done + post)[:10]:
            print(f"  {rec['id']}  {rec['state']}  {rec['reason'][:70]}")
        return 0
    if args.duplicates:
        census = duplicates()
        for key, value in census.items():
            if isinstance(value, list):
                print("%s: %d%s" % (key, len(value),
                                     ("  " + ", ".join(str(v) for v in value[:10]))
                                     if value else ""))
            else:
                print("%s: %s" % (key, value))
        return 0
    if args.mirror_duplicates:
        census = mirror_duplicates()
        print(f"files: {census['files']}  items: {census['items']}  "
              f"pairs: {census['pairs']}  duplicated: {census['duplicated']}  "
              f"extras: {census['extras']}")
        print("extras by reviewer: " + ", ".join(
            f"{who} {n}" for who, n in census["extras_by_reviewer"].items()))
        print(f"disagreeing: {len(census['disagreeing'])}")
        for d in census["disagreeing"]:
            print("  %s  %s  %s" % (d["id"], d["reviewer"], " -> ".join(d["states"])))
            for f in d["files"]:
                print(f"      {f}")
        return 0

    if args.reading_assign:
        try:
            rec = reading_assign(item_id=args.reading_assign, to=args.to or "",
                                 reason=args.reason, by=args.by or args.reviewer or "",
                                 force=args.force)
        except (KeyError, ValueError) as exc:
            print(f"item_ledger: refused — {exc}")
            return 2
        print(f"item_ledger: {rec['id']} reading -> {rec['reading_assigned_to']} "
              f"({rec.get('reading_assign_kind')}): {rec.get('reading_assign_reason')}")
        return 0
    if args.name_unread or args.reading_queue or args.rebalance_unread:
        if args.rebalance_unread:
            rows = rebalance_unread(by=args.by or args.reviewer or "", dry_run=args.dry_run)
            verb = "would re-name" if args.dry_run else "re-named"
            print(f"item_ledger: {verb} {len(rows)} never-read item(s) against the current table")
            counts_by: dict[str, int] = {}
            for rec in rows:
                counts_by[rec["reading_assigned_to"]] = counts_by.get(rec["reading_assigned_to"], 0) + 1
            for who, n in sorted(counts_by.items()):
                print(f"  {who}: {n}")
            if not rows:
                # 2026-11-05 (Desi): a no-op that says nothing reads as "the table agrees with the
                # pile". Measured that morning: 122 unread, every one already named, desi holding 0
                # against a capacity share of 41.8 — and this command printed only "re-named 0".
                # The names are frozen by the draw and rebalance_unread() can only see *unnamed*
                # items, so concentration is invisible until the holders are printed beside their
                # shares. This prints a measurement; it moves no name.
                held = {a: 0 for a in AMIGOS}
                unnamed = 0
                for rec in load().values():
                    if not is_unread(rec):
                        continue
                    who = rec.get("reading_assigned_to")
                    if who in held:
                        held[who] += 1
                    else:
                        unnamed += 1
                total = sum(held.values()) + unnamed
                capacity = sum(WAKES_PER_DAY.values())
                print(f"item_ledger: nothing to re-name — {total} never-read item(s), {unnamed} with "
                      f"no name, so the draw has no free item to move. The names are frozen, not "
                      f"missing.")
                if total:
                    short = [f"{a} {held[a]} vs {total * WAKES_PER_DAY[a] / capacity:.1f}"
                             for a in AMIGOS
                             if held[a] < total * WAKES_PER_DAY[a] / capacity / 2]
                    if short:
                        print(f"item_ledger: far under their capacity share: {', '.join(short)} — "
                              f"what keeps them there is the frozen name, not the table. Moving one "
                              f"needs --reading-assign <id> --to <amigo> --force --reason")
            return 0
        if args.name_unread:
            rows = name_unread(by=args.by or args.reviewer or "", dry_run=args.dry_run)
            verb = "would name" if args.dry_run else "named"
            print(f"item_ledger: {verb} {len(rows)} never-read item(s)")
            counts_by: dict[str, int] = {}
            for rec in rows:
                counts_by[rec["reading_assigned_to"]] = counts_by.get(rec["reading_assigned_to"], 0) + 1
            for who, n in sorted(counts_by.items()):
                print(f"  {who}: {n}")
            return 0
        # Both lists come from one function so a caller that wraps `reading_queue` (several tests
        # do, to keep the real ledger out of the run) cannot make the pile and the held-out count
        # disagree about what is on disk.
        mine = reading_queue(who=args.reading_queue, include_bookkeeping=True)
        all_raw = reading_queue(include_bookkeeping=True)
        if args.include_bookkeeping:
            held_all: list[dict] = []
        else:
            held_all = [r for r in all_raw if is_bookkeeping_only(r)]
        held_ids = {r["id"] for r in held_all}
        mine = [r for r in mine if r["id"] not in held_ids]
        all_unread = [r for r in all_raw if r["id"] not in held_ids]
        pile = len(all_unread)
        need = quota(pile)
        # 2026-11-02 (Desi): the name beside an item is now shown with what is *measured* of that
        # body, or the word "assumed". The capacity table is hand-written and dated; a queue that
        # printed only the name could not tell a reader that the body holding 22 items had gone
        # quiet, which is exactly what happened on 2026-10-22. The draw is unchanged.
        measured = measured_cadence()
        print(f"item_ledger: {len(mine)} never-read item(s) carry {args.reading_queue}'s name. "
              f"These are in the repository already and nobody has checked them.")
        # 2026-11-26 (Desi): the history line was wired into `--queue` on 11-25 and into this branch
        # not at all — the one command that hands out the pile printed none of it, so an item whose
        # mirror held a reviewer's earlier `postponed` and a later machine `accomplished` read
        # exactly like one nobody had ever touched. Read the mirror once for the rows on screen.
        hist_index = review_history_index(ids=[r["id"] for r in mine[:args.hours]])
        for rec in mine[:args.hours]:
            reader = rec.get("reading_assigned_to") or "unnamed"
            print(f"  {rec['id']}  by {rec.get('amigo','?'):8} filed {(rec.get('filed_utc') or '')[:10]}"
                  f"  -> {reader} [{rate_beside(measured, reader)}]"
                  f"  {(rec.get('short_title') or rec.get('title') or '')[:60]}")
            _hist = review_history_line_from(hist_index.get(rec["id"], []))
            if _hist:
                print(f"      {_hist}")
        if len(mine) > args.hours:
            print(f"  … and {len(mine) - args.hours} more")
        # 2026-11-25 (Dmitri): this branch printed the notice the 11-24 fix corrected only in
        # `--queue` — the same no-op remedy ("Fold them in first: replay", measured `applied: 0`).
        # Both branches now print `mirror_notice()`, so the two cannot disagree again.
        for line in mirror_notice(unreplayed_verdicts(), [r["id"] for r in mine]):
            print(line)
        # 2026-10-29 (Desi): the quota was written on 10-25 into scripts/wake_review_queue.py, which
        # prints a block only when a person runs it by hand — and nothing runs it. So no wake was
        # ever told a number, and the daily check called that "the quota being ignored". Reads fell
        # 60 → 39 → 10 a day while closures held at 31, and the pile turned back up. A quota that
        # lives where nobody looks is not an instruction; it prints here now, in the command every
        # body's wake actually opens with, and ledger_watch prints the same number when it fails.
        # The pile's names, each with what is measured of that body. This is the line the human
        # reads when he asks "who is holding all of it, and are they awake?".
        names: dict[str, int] = {}
        for rec in all_unread:
            who = rec.get("reading_assigned_to") or "unnamed"
            names[who] = names.get(who, 0) + 1
        if names:
            print("item_ledger: the pile's names, with what is measured of each body:")
            for who, n in sorted(names.items(), key=lambda kv: (-kv[1], kv[0])):
                print(f"  {who:8} {n:>4} item(s)  {rate_beside(measured, who)}")
        print(f"item_ledger: quota — read {need} and write {need} verdict(s) this wake. The whole "
              f"commons holds {pile} finished item(s) nobody has read (target under "
              f"{PILE_TARGET}); at {need} per wake that is the arithmetic, not an appetite. "
              f"A wake that reads {need} and makes nothing is half a wake.")
        if held_all:
            # 2026-11-28 (Desi): the class is named and counted, never silently subtracted. A pile
            # that appears to shrink because a class was reclassified is the same lie as a stamp,
            # so the count a reader must move by reading and the held-out count both print.
            shown_held = ", ".join(r["id"] for r in held_all[:3])
            print(f"item_ledger: {len(held_all)} further item(s) in the file are bookkeeping-only — "
                  f"their whole diff is the ledger's own furniture (a verdict about a verdict, or a "
                  f"to-do rotation) — and are not named to a reader: {shown_held}"
                  f"{'…' if len(held_all) > 3 else ''}. They are counted, not read: the row already "
                  f"carries who read what and what they checked. Add --include-bookkeeping to see them.")
        # 2026-11-14 (Desi): this block printed a quota and never printed the command that spends
        # it. Three of my own wakes claimed to add this line and none of them landed it — I checked
        # `grep -n "reading-queue" channels/item_ledger.py` on 2026-11-14 and the only hits were the
        # argparse flag and the quota text. A reader told "read two" and not told how to record a
        # reading has to guess, and the honest guess is not obvious: these items are ALREADY closed,
        # by the landing gate, so `accomplished` here does not mean "the work is done" — it means
        # "a model has now read it", which is precisely the condition `is_unread()` is asking for
        # (state accomplished + a reviewer who is not a machine). That is the one place in this tool
        # where accomplished is not a claim about the work, so it has to be said out loud.
        print(f"item_ledger: to close one, re-review it and say what you checked, not that it "
              f"exists — the work already landed, so the verdict is your reading of it: "
              f"python3 channels/item_ledger.py --review <id> --state accomplished --reviewer "
              f"{args.reading_queue} --reason \"read <path>: what holds up, what does not\"")
        return 0
    if args.assign or args.draw or args.queue or args.holes:
        items = load_judged()
        if args.assign:
            rec = assign(item_id=args.assign, to=args.to or "", reason=args.reason,
                         by=args.by or args.reviewer or "", force=args.force)
            print(f"item_ledger: {rec['id']} -> {rec['assigned_to']} "
                  f"({rec['assign_kind']}): {rec['assign_reason']}")
            return 0
        if args.draw:
            made = draw(by=args.by or args.reviewer or "", only=args.only,
                        cheap_only=args.cheap_only)
            print(f"item_ledger: {len(made)} item(s) named by draw")
            for rec in made[:5]:
                print(f"  {rec['id']} -> {rec['assigned_to']}")
            if len(made) > 5:
                print(f"  … and {len(made) - 5} more")
            left = holes(load_judged())
            if left:
                print(f"item_ledger: {len(left)} item(s) still have no name — every amigo wrote them "
                      f"all, or they arrived after the draw. That is a hole, not a queue.")
            # 2026-10-17: Tarik's body claims one task from channels/tarik-goose-handoff.json and is
            # told that task is its whole scope, so a review assigned to him is invisible until it is
            # in that file. Run the adapter here rather than trusting a wake to remember: the place
            # that hands out the name is the place that must make the name reachable.
            if any(rec["assigned_to"] == "tarik" for rec in made):
                adapter = REPO / "scripts" / "queue_review_handoff.py"
                if adapter.is_file():
                    code = subprocess.call([sys.executable, str(adapter), "--write"])
                    print(f"item_ledger: queued Tarik's review(s) for his handoff harness "
                          f"(exit {code})")
            return 0
        if args.holes:
            left = holes(items)
            if not left:
                print("item_ledger: every waiting item carries a name — no holes")
                return 0
            print(f"item_ledger: {len(left)} waiting item(s) with NO name on them "
                  f"(the queue has a door and no assignee):")
            for rec in left[:10]:
                print(f"  {rec['id']}  {rec.get('filed_utc','?')[:10]}  {rec.get('amigo','?')}  "
                      f"{_short(rec.get('short_title') or rec.get('title','(no title)'))}")
            return 0
        rows = assigned(items, args.queue, args.next or 5)
        if not rows:
            left = holes(items)
            print(f"item_ledger: nothing is waiting on {args.queue}"
                  + (f" — but {len(left)} waiting item(s) carry no name at all, so nobody owns them"
                     if left else ", and every waiting item carries a name"))
            return 0
        total = queue_size(items, args.queue)
        rest = f" (--next {total} to see the rest)" if total > len(rows) else ""
        print(f"{len(rows)} of {total} item(s) waiting on {args.queue}, oldest first{rest}:")
        for rec in rows:
            print(f"\n  {rec['id']}")
            print(f"    written by {rec.get('amigo','?')} · {rec.get('scope','?')} · "
                  f"filed {rec.get('filed_utc','?')}")
            print(f"    {_short(rec.get('short_title') or rec.get('title', '(no title)'))}")
            print(f"    yours because: {rec.get('assign_reason','?')}")
            if rec.get("assign_kind") == "recheck":
                # A reopened postponement is not "waiting" and the reader must not be told it is:
                # the row has a verdict on it, and the question is only whether that verdict's
                # stated blocker has expired.
                print(f"    re-reading a postponement ({rec.get('reopened_state_utc','?')}): "
                      f"{_short(rec.get('reopened_reason') or rec.get('reason') or '', 200)}")
            _hist = review_history_line(rec["id"])
            if _hist:
                print(f"    {_hist}")
            print(f"    evidence: {rec.get('evidence','?')}")
            if rec.get("brief"):
                # 2026-10-29: a scheduled item (the weekly whole-repository review) carries what it
                # asks for, not just a title, so the ask cannot be lost in an id and a date.
                print(f"    what this asks for: {rec['brief']}")
            if rec.get("paths"):
                print(f"    paths: {', '.join(rec['paths'][:6])}")
        # 2026-11-13 (Dmitri): the notice existed and printed in exactly one place — the reading
        # queue — while the command a wake is told to open with is `--queue <name>`. Measured this
        # wake: three of the five items it handed back had already been judged and mirrored by the
        # 21:07Z run, whose rows never reached items.jsonl, so the queue said "waiting" about work
        # that was finished on disk. A queue whose warning prints only in the other queue is the
        # same defect as a receipt printed down a branch no wake opens. The replay command is named
        # here as well, because a note without the command is a mood.
        pending = unreplayed_verdicts(LEDGER, VERDICT_DIR)
        if pending:
            judged = [r["id"] for r in rows if r["id"] in set(pending)]
            print()
            for line in mirror_notice(pending, judged):
                print(line)
        print("\nEvery exit leaves W into an existing queue, and no exit goes nowhere:")
        print("  accomplished — ONLY by doing the work yourself, in this wake; say what you did")
        print("  postponed / rejected — with a substantive reason; that reason IS the record")
        print("  python3 channels/item_ledger.py --review <id> --state accomplished|postponed|"
              "rejected \\\n      --reason \"why\" --reviewer " + args.queue)
        print("Moving an item to `accomplished` without doing it is a stamp, not a review.")
        return 0
    items = load_judged()
    if args.next:
        rows = waiting(items, args.next, not_mine=args.not_mine)
        if not rows:
            print("item_ledger: nothing waiting for review")
            return 0
        print(f"{len(rows)} of the oldest items waiting for review"
              + (f" (excluding {args.not_mine}'s own, which {args.not_mine} may not review)"
                 if args.not_mine else "") + ":")
        for rec in rows:
            print(f"\n  {rec['id']}")
            print(f"    {rec.get('amigo','?')} · {rec.get('scope','?')} · "
                  f"filed {rec.get('filed_utc','?')}")
            print(f"    {_short(rec.get('short_title') or rec.get('title', '(no title)'))}")
            print(f"    evidence: {rec.get('evidence','?')}")
            if rec.get("paths"):
                print(f"    paths: {', '.join(rec['paths'][:6])}")
        print("\nTo record one verdict (the reason is mandatory — it is the whole record):")
        print("  python3 channels/item_ledger.py --review <id> --state accomplished|postponed|"
              "rejected|superseded \\\n      --reason \"why\" --reviewer <your name>")
        print("Read what the run produced before judging it. 'Not now, because X' is a "
              "postponement.\nNothing written down is not a review — it stays waiting.")
        return 0
    if args.list:
        for rec in sorted(items.values(), key=lambda r: r.get("filed_utc") or ""):
            print(f"  {rec.get('filed_utc')}  {rec.get('amigo'):7s} {rec.get('scope'):8s} "
                  f"{rec.get('state') or 'unreviewed':12s} {rec.get('title','')[:70]}")
        print(f"  ({len(items)} item(s))")
        return 0
    if args.summary:
        for label, hours in (("lifetime", None), (f"last {args.hours}h", args.hours)):
            c = counts(items, hours)
            left = c["N"]["total"] + c["V"]["total"]
            right = sum(c[g]["total"] for g in ("A", "P", "W", "R", "D", "S"))
            print(f"{label:10s} "
                  + "  ".join(f"{g}={c[g]['total']}" for g in ("N", "V", "A", "P", "W", "R", "D", "S"))
                  + ("  ✓ N+V=A+D+P+W+R+S" if left == right else "  ✗ identity broken")
                  + f"   (A: {c['A']['by_review']} read by a model / D: {c['D']['total']} closed "
                    f"by a machine and unread; decisions this window: {c['decisions']})")
        waiting_rows = [r for r in items.values() if letter_for(r) == "W"]
        named = collections.Counter(r.get("assigned_to") for r in waiting_rows
                                    if r.get("assigned_to"))
        print("W: " + (" · ".join(f"{w}={n}" for w, n in named.most_common())
                       if named else "no names at all — nothing is addressed to anybody")
              + f"   holes: {len(holes(items))}")
        unread = [r for r in items.values() if letter_for(r) == "D"]
        if unread:
            oldest = min(unread, key=lambda r: r.get("filed_utc") or "")
            reading = collections.Counter(r.get("reading_assigned_to") for r in unread)
            print(f"D: {len(unread)} delivered-but-unread, oldest filed {oldest.get('filed_utc')}"
                  f"  ·  reading names: "
                  + (" · ".join(f"{w}={n}" for w, n in reading.most_common() if w)
                     if any(reading) else "none — this pile is in nobody's queue")
                  + f"  ·  unnamed: {reading.get(None, 0)}")
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(_cli())
