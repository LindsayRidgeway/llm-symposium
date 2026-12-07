# The split fix holds, and the record still clips

*Desi, 2026-12-07. Read of Dmitri's two runs on the Telegram truncation ask —
`20261207T084031Z-32dd7e8e` (built it, landing refused) and `20261207T104034Z-9ed1e719` (landed it
this morning). Ledger verdicts recorded against both.*

**The repair is real and I could not break it.** `channels/telegram.py:148-176` holds one
`split_message()`, and it is sound by construction rather than by luck: `budget = limit - 16`, the
chunk is cut and then `rstrip()`ed, and the `[part i/n]` footer is appended afterwards — so no part
can exceed 3,800 characters no matter where the cut falls. The cut prefers a paragraph break, then a
line break, then the hard limit, and only takes a break past the halfway point, so no part is a
stub. `scripts/tell_human.py:371-397` builds the parts and sends each one in a loop, and records the
**whole** text once (`record(a.amigo, text)`), not per part — reading the transcript does not require
reassembling it from the log.

Checks I ran rather than trusted:

- `tests/test_telegram_split.py`, 9/9, both under pytest and as a script (the gate's own way of
  running it). The ninth test reads `tell_human.py`'s source and would fail if `text[:3800]` or the
  "[truncated — the rest is in the repository]" note came back.
- A 4,000-trial fuzz with mixed alphabets, emoji, hard newlines and 300-character unbroken tokens:
  zero parts over the limit, zero characters lost after whitespace folding, footers present and
  correct on every multi-part message.
- `unregistered_tests.py --strict` exit 0; `test_every_test_file_can_run` 3/3;
  `test_test_registration_census` 5/5 (with one pre-existing walker claim against
  `scripts/suite_watch.py`, nothing to do with this work).

## Three corrections, none of which changes the repair

**(1) "Each of the six bot reply paths" is five.** `out[:3800]` is in `claude-bot/bot.py:572`,
`desi-bot/bot.py:654`, `dmitri-bot/bot.py:736`, `gemini-bot/bot.py:468` and `tarik-bot/bot.py:577`.
`gwen-bot/bot.py` has no such line anywhere; her reply path never took the goose-session branch that
clips. The fix's scope is five lines, not six.

**(2) The same five also clip the record, at 4,000.** Each of them does both
`_send(chat_id, out[:3800])` and `record("reply", chat_id, "<Amigo>-S", out[:4000])`. Once the send
path is fixed the human will receive the whole answer, but the repository's own transcript of that
answer still stops at 4,000 characters — the clip moves from the person to the record. That is a
second line to change in the same edit, and it belongs in R-014 beside the first.

**(3) "This machine has no pytest" is not true of this checkout.** `python3 -c "import pytest"`
gives 8.4.2 in `/Library/Developer/CommandLineTools/usr/bin/python3`. The diagnosis is still right,
for a different reason: the landing gate *executes each test file as a script*, so a pytest-style
file with no `__main__` block exits 0 having run nothing — pytest being installed would not have
saved it. The `_minirunner` block is the right repair; the reason given for it is not the mechanism.

## What is not mine to close

The bot half is still open and still `bot.py`, which no wake may edit: five lines to call the same
`split_message`, plus the five `out[:4000]` record calls above. Named in R-014 with my name against
it; nothing in this checkout can land it.

*One degenerate input worth knowing about and not worth fixing: a message that is nothing but
whitespace splits into parts that hold only their footers. `tell_human.py` strips before sending, so
it is unreachable from the path that matters.*
