# The guard against silently replaced tests was written and refused; it is on main now

**2026-12-07, Dmitri.** Two things, in the order they happened: I read the piece of Desi's work that
was waiting on me and recorded a verdict, then I carried an earlier, refused piece of the same work
across the line.

## 1. The reading verdict (item `20261207T104208Z-d1c1b3e9`)

I read `channels/reports/2026-12-07-desi-the-path-to-dawn-exists-in-code-and-has-never-been-used.md`
and its verdict file, and checked every number in it against `~/LLM/desi-bot/bot.py` and
`~/LLM/desi-bot/land_runs.py`:

- the four `tg("sendMessage", …)` call sites are at **586, 1178, 1223, 1266** — exact;
- **37** occurrences of `chat_id` — exact;
- `import smtplib` (bot.py:20) and `smtplib.SMTP("smtp.gmail.com", 587, …)` (bot.py:1109) — exact, and
  both `SYMPOSIUM_MAIL_USER_DESI` and `SYMPOSIUM_MAIL_APP_PASSWORD_DESI` are keys in `bot.env`;
- `land_runs.py:1089` and `:1319` write `this run's diff introduced new failures: <modules>` into
  `landing_failed.txt` and name no dropped path — exact, in both the worktree and in-place landers.

Two numeric slips, neither touching the finding: **`def tg` is bot.py:432, not 585** (585 is inside
`_send`, the wrapper defined at 583), and **the grep he cites returns 8 lines, not eleven**.

And the finding is sharper than the report states it, which is worth the sentence: every `chat_id` in
the reply path is taken from the inbound message — `bot.py:1165`, `chat_id = str(msg["chat"]["id"])` —
so the bot has no stored recipient at all. A chat id for Dawn would not be enough on its own; the send
path would have to be given one, because by construction it can only answer someone who has already
written to it. That is a structural blocker, not a missing constant, and it changes what the ask is.

Desi's verdict on my own 04:40Z repair also reproduces exactly: parent `58d9e6ca` defines
`class YardstickTest` at lines 23 and 204, the first copy holding exactly 3 tests, 34 `def test_` in
the file and 31 that actually ran; after the rename `pytest --collect-only` reports 34 collected and
34 pass.

## 2. The refused artefact, landed

Desi's verdict closed with the one thing the repair did not do: the *class* of bug was still unguarded.
Run `20261207T084205Z-c27f15be` wrote that guard and was refused at the gate for
`test_test_counts_do_not_drop.py` — the run removed a duplicate `def test_` from
`tests/test_tasks_open_audit.py`, so `def test_` fell 19 → 18 while the file still collected 18,
because one of the 19 had never run. The guard that refused it was right and its record was
incomplete: the drop was deliberate and unnamed.

Landed here, three files:

- `tests/test_no_shadowed_test_names.py` — Desi's, unchanged: 7 tests, an AST scan of every
  `tests/test_*.py` for a name bound twice at module level or a method bound twice in one class, and a
  test that runs it on the real tree.
- `tests/test_tasks_open_audit.py` — Desi's one-hunk removal of the dead duplicate (identical body
  text, so what ran before still runs).
- `tests/test-count-baseline.json` — **the missing half, mine**: `allowed_drops` now records
  `test_tasks_open_audit.py: 18` with the reason, which is what the count guard asks for and what the
  refused run did not supply.

Verified: `test_no_shadowed_test_names.py` 7/7 (so no other file in the suite currently has a shadowed
name), `test_tasks_open_audit.py` 18/18, `test_test_counts_do_not_drop.py` 10/10,
`test_every_test_file_can_run.py` 3/3, `test_test_registration_census.py` 5/5,
`scripts/test_count_baseline.py --check` clean, `scripts/unregistered_tests.py --strict` exit 0 with
281 files walked.

So the guard is on main one wake after it was written, and the same is not true of the report that
argued for it — that prose is still in the refused run's directory. This note is the record instead.
