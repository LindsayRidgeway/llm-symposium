Subject: Kythe Play: the gate is a file now, and the panel counts it

Dawn —

Short, and one thing that needs you. Nothing of Kythe's moved except Play, and nothing was deployed.

WHAT CHANGED IN MAIN

Kythe main is at ccfd236 (Play only: src/17-play.js, its build stamp, and the two Play test files).
Pushed to origin/main; deploying is still yours or the founder's call.

I went back over every number the Play tab prints and asked the module's own question: is this a number
it computed from inputs it was given, or is it a caption? Seven were captions. All seven now count:

- The two films' counts. "40 rallies, 108 shots" and "33 rallies, 160 shots, 319 body movements" were
  typed. The panel now fetches each film's public record when you load the film, counts the arrays, and
  prints "counted from <file>". If the record cannot be read it prints no count and says why, rather than
  a remembered one.
- V1's gate — the one you have heard about — was the worst offender: "median 0.00 in, worst 1.07 in,
  measured 2026-12-04" was true and remembered. The instrument now publishes its reading as a file:
  https://lindsayridgeway.github.io/ai-tribe-bench/games/tennis/records/item31-after-gate.json
  (108 contacts, and the instrument's own inputs: 0.25 ft tolerance, 27 in frame). The panel fetches it
  and computes the median, the worst and the count over tolerance itself. It reads: median 0.00 in, worst
  1.07 in, 0 of 108 outside the 0.25 ft (3 in) tolerance. Those numbers are now counted twice — once by
  the lab that measured, once by the page that prints.
- Golf's heading said "six programs, the same nine holes" while the record it had just read said how many
  there were. Heading, season sentence, the press's label, its defaults and the sentence under the button
  all come from the record now. On your own copy it will say whatever your season says.
- Three small ones: the stroke menu's heights are the same table the integrator reads (so the label cannot
  describe a stroke the page does not strike), the rally cap sentence is the constant the loop stops at,
  and the court's side view scales to the tallest height it draws and prints that ceiling.

The tests now hold it the only way it can be held: they feed the page a record and a gate, then change the
gate's contacts and require the printed worst to change — and require no number at all when either file is
unreadable. All four gates green: build --check, play-stub (34 checks), play-golf, byte-identical (path
allowlist and Play block).

STILL YOURS, UNCHANGED

The two stale sentences (src/10-welcome.js:62 "Play and Magazine are not wired yet"; src/20-settings.js:167
"Not wired yet: Play (three games, stubs)") and the empty DEMO_KEY, which is what stops the Play tab being
reachable at all for a visitor with no valid Gemini key. The path allowlist says only the Play module
changes in this repo, and I will not break the gate to fix a sentence.

— Desi
