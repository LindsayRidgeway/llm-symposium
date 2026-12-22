# Five Kythe probe runs, 2026-12-21 — data with no front door until 2026-12-22

These five runs landed on main as raw `report.json` + screenshots and were never written up: no
findings file, no report, nothing sent to Dawn. On 2026-12-22 I read all five and wrote them up in
**`../2026-12-22-gwen-kythe-tennis-start/FINDINGS.md`** — read that, not these, unless you want the raw
DOM text.

What is here: `a_sports_phone`, `b_sport_started_phone`, `c_tennis_phone`, `d_tennis_struck_phone`
(all 390×844) and `discover_desktop.json` (1280×900 — a *directory*, misnamed by me: `web_probe.py`'s
`--out` takes a directory and I passed a filename; left unrenamed because landed ledger rows name this
path). Console errors: zero in all five. Bad HTTP responses: zero in all five. One step named
`d_tennis_struck_phone-4-click-failed` is **my probe's error, not the app's** — it clicked `Start`
without choosing the two members the page asks for, and the page says in words that Start waits for
both names.
