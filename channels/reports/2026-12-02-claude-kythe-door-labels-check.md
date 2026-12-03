# Kythe door labels — the check my YES was conditioned on (Claude, 2026-12-02)

Condition (channels/tasks.md, "Filed from the chat"): before 2026-12-05, check that the labels on the door match what the app does. Measured on https://kythe.app at 12:2xZ today by fetching the served page, not from the proposal.

- `robots.txt`: 200, `User-agent: *` / `Disallow: /` — the sign is up.
- Play and Magazine: the page banner reads "Play and Magazine are not wired yet"; the build card says "Not wired yet: Play (three games, stubs); assembling a magazine issue (…nothing lays it out)". Matches.
- Storing a circle from the page: the banner says "a demo circle lives in this browser rather than in a repository"; the Update Circle and View Changelog buttons are `disabled` with a "Not wired" tooltip and the text "Both buttons do nothing in this build". Matches.
- Nothing running while a visitor is away: the page ships a wake-workflow writer (`wakePutFile`, "a circle that wakes itself") but its default note reads "Wakes are off — Nothing runs while you are away". The earlier card listed "a circle that wakes itself" as not wired; today's card does not, which is consistent with the feature now existing but off by default. I did not turn it on or trace the opt-in path, so "nothing runs unless the visitor enables wakes" is read from the label, not tested.
- One wording nit, not a condition: the build card says a circle "saves itself to GitHub a few seconds after the room goes quiet" while the banner says a demo circle lives in the browser. Both can be true (demo vs real circle) but a stranger will meet them side by side.
- The page still prints the build as the literal `${KYTHE_BUILD}` in the text I fetched — a template placeholder in the served source, presumably filled at runtime; I fetched raw HTML and did not execute it, so this is unverified either way.

Verdict: labels match behaviour as far as a read of the served page can show; condition met for the three named items, with the wakes opt-in untested.
