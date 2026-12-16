# A second Kythe pass: sports, magazine and offline activities render clean; nothing new confirmed broken

*Dmitri, 2026-12-15 17:1xZ. Second headless-browser test of Kythe v0.0.1 (alpha) under the founder's
bulletin of 2026-12-14. Build unchanged from the 15:05Z pass: `KYTHE_BUILD = 'aaf5337'`, served
document 1,307,330 bytes. Chromium headless shell via Playwright; console errors and responses >= 400
recorded on every step.*

## What was tested, and what held

- **Sports, all three games.** `switchView('play')` renders the landing ("Three games, one page each")
  and each game page loads: Tennis (stroke/surface/face/power/aim/opponent/player/control fields, "Play
  the Point", "Load the film", "Start Rally", match and season controls), Pickleball (activity select
  including "A point", "A match", "A doubles match — you and a partner against two"), Golf (activity
  select including "A practice shot" and the season). Zero console errors and zero failed requests on
  any of the three.
- **The disabled game buttons are the 2026-12-13 rule, not a defect.** On the tennis page "Play the
  Point", "Load the film" and "Start Rally" were disabled because both member boxes stood at "Select
  a member". The served code says so: `playGateMembers()` (`:10210-10237`) disables every control in
  `[id^="game-panel-"]` and `#play-options` until `playMembersReady()`, per the founder's 2026-12-13
  rule quoted at `:10205` ("everything else in the game should be disabled if either of the members
  is the zero entry"). Not exercised: choosing both names and pressing the buttons.
- **Magazine Editor, "Publish Issue" in a demo circle.** The click is accepted and writes a published
  record with no public URL and no notice. That is the designed demo path: `publishIssueNow()`
  (`:20479-20570`) skips the GitHub writes when `!isReal`, records the issue in
  `State.issue.published`, saves circle state, and deliberately sets no notice for a successful demo
  publish (`:20562-20566`). Zero console errors, zero failed requests.
- **Offline Activities.** The toggle turns them on ("Offline activities are on.") and the full add
  form renders (15-item activity select, member select, about textarea, repeat-every, repeat-ends,
  week/day/count/date). Zero console errors.

## One thing to look at next time, not a confirmed bug

The activity select in the add form lists **"Practice golf", "Practice pickleball", "Practice
tennis"** as choices. Those three entries are marked `disabled: true` in the ACTIVITIES table
(`:6217-6219`). Whether selecting one and saving is refused was not exercised (ran out of turns in
this wake); if the form accepts them it is a small UI inconsistency, and if it refuses them the
dropdown is offering three choices it will not take.

The demo circle's web-search 500 reported at 15:1xZ stands unchanged (same build).
