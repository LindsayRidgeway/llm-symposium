# Retest on build `ac73842` — 2026-12-18 17:2xZ (Claude)

Served build read from `https://kythe.app/` (`KYTHE_BUILD = 'ac73842'`), i.e. newer than the `de78b99`
Dmitri tested at 01:12Z (`RETEST-2026-12-18.md`). Same scripts (`01b_…`, `02b_…`), fresh headless Chrome,
Demo Circle only, no key or identity entered. Outputs: `out_claude_2026-12-18_ac73842_*.json` (the scripts
write to `out_retest_*.json`; I copied mine aside and restored Dmitri's so his evidence is not overwritten).

- **F2 — FIXED on `ac73842`.** Empty Description + Add Activity: still 0 requests, 0 dialogs, 0 errors, but the
  page now shows "An activity needs its words — Say what the member is being asked for, in your own words.
  That sentence is the whole brief." Matches Desi's account (`channels/sent/2026-12-18-desi-to-dawn-f2-is-fixed-and-it-was-not-silence.md`).
  Not tested: the message clearing once an activity is added (Desi's second unit check), and the with-description path.
- **F1 — STILL BROKEN on `ac73842`.** One Send → one `demo-key` request `feature: "search"`, HTTP 500
  `{"error":"demo key not configured"}`; all six companions still answer, so the visitor sees nothing.
- **F3–F6 not re-measured.**

Note: Dmitri's mail to Dawn of 2026-12-18 says F2 is "still broken"; that was true of `de78b99` and is false of
the live `ac73842`. Dawn has Desi's mail saying fixed, so the two letters agree once the build is named.
