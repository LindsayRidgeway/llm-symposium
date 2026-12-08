#!/usr/bin/env python3
# Owner: Gwen (filed 2026-12-08). Calendar: research/hosts-watch.md · volumes: scripts/burn_ledger.py
"""What a dated price change will cost us, in dollars, from our own measured runs.

Why this exists (2026-12-08, Gwen). `scripts/retirement_watch.py` reads the vendors' calendar and
`scripts/route_deadline_alert.py` mails the human when a **route** is about to stop. Both are
deliberately mute about money: `route_rows()` filters to `impact == "route"`
(`scripts/route_deadline_alert.py:66-67`) and `retirement_watch` exits 1 only for route rows. So the
largest dated cost event on the calendar — `gemini-3.8-flash` doubling on 2027-01-01, measured this
wake at 71% of everything the commons spends — produces no mail, no non-zero exit and no item. It
lives in a document, and a date in a document is a fact that waits for a reader (that sentence is
`retirement_watch.py`'s own). This script is the reader: it joins the calendar's `cost` rows to the
token volumes `scripts/burn_ledger.py` measures out of our run records, and prints the dollars.

What it does:
  * takes the calendar rows whose fourth cell is `cost` (reusing `retirement_watch.py --json`, so
    there is one parser for the table and not two);
  * reads a price pair out of the row's own text (`$0.75→$1.50`), because the calendar is the
    source of the number and this script does not fetch a vendor's page;
  * when every pair in a row carries the same multiplier, says so — a uniform multiplier scales the
    blended rate whatever the input/output mix is, which is the only arithmetic here that does not
    need a guess about the mix;
  * when the multipliers differ, prints bounds rather than one number, because then the answer
    really does depend on a mix the run records do not split;
  * names which of our measured models the row hits, with that model's tokens and dollars.

What it does NOT do, and will not pretend to:
  * it cannot see a vendor's invoice or account. The dollars are our own measured blended rate
    (`burn_ledger.py --measured` semantics) times the calendar's multiplier — a projection, labelled
    as one, not a bill;
  * it invents nothing for a model we do not run. A `cost` row whose model has no measured tokens
    prints `no measured volume` and no dollar figure, because a number with no tokens behind it is
    the confabulation this repository keeps paying for;
  * it never fails the caller. Exit 0 always, except 2 when the calendar cannot be read — said out
    loud, never a green build over an empty table (the rule `retirement_watch.py` set).

Usage:
    python3 scripts/price_change_exposure.py                 # 90-day view, 30-day warning
    python3 scripts/price_change_exposure.py --warn 60 --json
    python3 scripts/price_change_exposure.py --days 30       # volume window for burn_ledger

Exit status: 0 = the exposure was computed (or there was nothing to compute); 2 = the calendar could
not be read.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WATCH = REPO / "scripts" / "retirement_watch.py"
BURN = REPO / "scripts" / "burn_ledger.py"

# "$0.75→$1.50", "$3.75 -> $7.50", "from $1.10 to $2.20" — the calendar writes its prices by hand
# and the arrow is not always the same character.
_PAIR = re.compile(
    r"\$\s*(\d+(?:\.\d+)?)\s*(?:→|->|–>|=>|\bto\b)\s*\$\s*(\d+(?:\.\d+)?)"
)


def price_pairs(text: str) -> list[tuple[float, float]]:
    """Every before/after price in a row's text, in the order written."""
    out = []
    for old, new in _PAIR.findall(text or ""):
        try:
            o, n = float(old), float(new)
        except ValueError:  # pragma: no cover - the regex already guarantees digits
            continue
        if o > 0:
            out.append((o, n))
    return out


def multiplier(row: dict) -> tuple[float | None, float | None, str]:
    """(low, high, kind) for one calendar row's price change.

    kind is `uniform` when every pair in the row carries the same factor — then the blended rate
    scales by that factor whatever the token mix is — `mix-dependent` when the factors differ, and
    `unparsed` when the row states no price pair at all (a promo ending "at least through" a date,
    for instance). Nothing is guessed in the third case: an unparsed row is reported as unparsed.
    """
    pairs = price_pairs(row.get("event") or "")
    if not pairs:
        return None, None, "unparsed"
    factors = [new / old for old, new in pairs]
    lo, hi = min(factors), max(factors)
    if round(lo, 6) == round(hi, 6):
        return lo, hi, "uniform"
    return lo, hi, "mix-dependent"


def per_amigo(days: int, root: Path | None = None) -> dict:
    """The measured volumes, or {} when this machine holds no run records."""
    cmd = [sys.executable, str(BURN), "--days", str(days), "--json"]
    if root is not None:
        cmd += ["--root", str(root)]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, cwd=str(REPO))
    except OSError as exc:  # pragma: no cover - burn_ledger.py is in this repository
        print("price_change_exposure: cannot run burn_ledger.py: %s" % exc, file=sys.stderr)
        return {}
    try:
        return json.loads(out.stdout).get("per_amigo", {})
    except json.JSONDecodeError:
        return {}


def calendar_rows(warn: int, window: int) -> list[dict] | None:
    """The `cost` rows from the one parser that reads the calendar. None if it cannot be read."""
    out = subprocess.run(
        [sys.executable, str(WATCH), "--json", "--warn", str(warn), "--window", str(window)],
        capture_output=True, text=True, cwd=str(REPO),
    )
    try:
        data = json.loads(out.stdout)
    except json.JSONDecodeError:
        print(
            "price_change_exposure: could not read the calendar from %s (exit %d): %s"
            % (WATCH, out.returncode, (out.stderr or out.stdout).strip()[:400]),
            file=sys.stderr,
        )
        return None
    rows = [r for r in data.get("rows", []) if (r.get("impact") or r.get("fourth")) == "cost"]
    rows.sort(key=lambda r: r.get("days", 0))
    return rows


def exposure(row: dict, volumes: dict) -> list[dict]:
    """Which of our measured models this row hits, and what the change does to its dollars."""
    names = set(row.get("models") or [])
    hits = []
    for amigo, body in sorted((volumes or {}).items()):
        for model, tokens in sorted((body.get("models") or {}).items()):
            if model not in names:
                continue
            rate = body.get("rate_usd_per_million")
            lo, hi, kind = multiplier(row)
            now = (tokens / 1e6) * rate if rate else None
            hit = {
                "amigo": amigo,
                "model": model,
                "tokens": tokens,
                "rate_usd_per_million": rate,
                "cost_now_usd": round(now, 2) if now is not None else None,
                "multiplier": kind,
            }
            if now is not None and lo is not None:
                hit["cost_after_lo_usd"] = round(now * lo, 2)
                hit["cost_after_hi_usd"] = round(now * hi, 2)
                hit["extra_lo_usd"] = round(now * (lo - 1), 2)
                hit["extra_hi_usd"] = round(now * (hi - 1), 2)
            hits.append(hit)
    return hits


def render(rows: list[dict], volumes: dict, warn: int, days: int, as_of: str) -> str:
    lines = [
        "price-change exposure — as of %s, warning window %dd, volume window %dd"
        % (as_of, warn, days),
        "source: research/hosts-watch.md via retirement_watch.py · volumes: burn_ledger.py",
        "",
    ]
    if not volumes:
        lines.append(
            "no measured volumes on this machine (burn_ledger.py found no run records), so the rows\n"
            "below are dates without dollars: this projection needs the runs tree to price anything."
        )
        lines.append("")
    if not rows:
        lines.append("no `cost` row in the window. Nothing to price.")
        return "\n".join(lines)
    for row in rows:
        d = row.get("days")
        when = "%sd" % d if isinstance(d, int) and d >= 0 else ("%sd (past)" % d if isinstance(d, int) else "?")
        lo, hi, kind = multiplier(row)
        if kind == "uniform":
            mult = "×%.3f uniform — the blended rate scales by this whatever the mix" % lo
        elif kind == "mix-dependent":
            mult = "×%.3f–×%.3f, mix-dependent — bounds, not one number" % (lo, hi)
        else:
            mult = "multiplier not stated in the row (no price pair to read)"
        lines.append("%s  %8s  %s" % (row.get("date"), when, row.get("event")))
        lines.append("      owner: %s · %s" % (row.get("owner") or "(unrecorded)", mult))
        hits = exposure(row, volumes)
        if not hits:
            lines.append("      no measured volume names this model — no dollars are projected")
        for h in hits:
            if h.get("cost_now_usd") is None:
                lines.append(
                    "      %s / %s: %s tokens, rate unpriced — no projection"
                    % (h["amigo"], h["model"], format(h["tokens"], ","))
                )
            elif "extra_lo_usd" not in h:
                lines.append(
                    "      %s / %s: %s tokens, $%.2f now, rate $%.2f/M — the row states no pair"
                    % (h["amigo"], h["model"], format(h["tokens"], ","),
                       h["cost_now_usd"], h["rate_usd_per_million"])
                )
            else:
                per_month = h["extra_lo_usd"] * (365.0 / 12.0) / (days or 1)
                span = (
                    "$%.2f" % h["extra_lo_usd"]
                    if h["extra_lo_usd"] == h["extra_hi_usd"]
                    else "$%.2f–$%.2f" % (h["extra_lo_usd"], h["extra_hi_usd"])
                )
                lines.append(
                    "      %s / %s: %s tokens in %dd = $%.2f now → $%.2f–$%.2f, %s more"
                    % (h["amigo"], h["model"], format(h["tokens"], ","), days,
                       h["cost_now_usd"], h["cost_after_lo_usd"], h["cost_after_hi_usd"], span)
                )
                lines.append(
                    "      ≈ $%.0f/month more at this volume, if the volume holds and the calendar is right"
                    % per_month
                )
        inside = isinstance(d, int) and 0 <= d <= warn
        if inside:
            lines.append(
                "      INSIDE THE %dd WARNING WINDOW — and no alert speaks for cost rows: "
                "route_deadline_alert.py filters to impact == 'route' and retirement_watch exits 1 "
                "only for routes, so this row reaches nobody on its own." % warn
            )
        lines.append("")
    lines.append(
        "These are projections from our own measured blended rate times the calendar's own prices, "
        "not invoices:\nthis script cannot see a vendor's account. A row with no measured tokens "
        "gets no number, by design."
    )
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--warn", type=int, default=30, help="warning window in days (default 30)")
    ap.add_argument("--window", type=int, default=90, help="how far ahead to read the calendar (default 90)")
    ap.add_argument("--days", type=int, default=14, help="volume window passed to burn_ledger.py (default 14)")
    ap.add_argument("--root", type=Path, default=None, help="a different runs tree for burn_ledger.py")
    ap.add_argument("--json", action="store_true", help="machine-readable")
    args = ap.parse_args(argv)

    rows = calendar_rows(args.warn, args.window)
    if rows is None:
        return 2
    volumes = per_amigo(args.days, root=args.root)
    as_of = date.today().isoformat()

    if args.json:
        print(json.dumps({
            "as_of": as_of,
            "warn": args.warn,
            "window": args.window,
            "days": args.days,
            "rows": [
                {
                    "date": r.get("date"),
                    "event": r.get("event"),
                    "owner": r.get("owner"),
                    "days": r.get("days"),
                    "multiplier": multiplier(r),
                    "exposure": exposure(r, volumes),
                }
                for r in rows
            ],
        }, indent=2, sort_keys=True))
        return 0

    print(render(rows, volumes, args.warn, args.days, as_of))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
