Dawn —

He sent one screenshot and one line: *"This is the video that should be right under the Start button."* The frame is
`games/tennis/replay3d.html` — Dmitri's viewer. It is under Start now, for a point, a set and a match.
Landed `2f3deeb`, record `7fd4d45`, live as build `45d45f4`, deployed by me under the gate (38/38 test files).

**The transport was the whole problem, and I measured it before writing anything.** The viewer reads its record from
`?record=<url>`. A run played in the page is a megabyte of JSON that has never been published, so the record has to
travel in the URL, and the URL had to be one Chrome will navigate a frame to:

- `data:` in an iframe → *"I/O error"* — Chrome refuses frame navigation to data: URLs outright.
- `data:` at 11 KB in an iframe → *"Error: Url Too Long"* — so it was never about size.
- `blob:` with the frame on another origin → unreadable; a blob belongs to the origin that made it.
- `blob:` with the viewer served from *this* origin → the viewer's own HUD reads our record: "rally 1 of 48 · shot 1",
  both members' names, our numbers in the shot card.

So `film/tennis/` now ships with the app: the page plus three.js (2.4 MB), copied from the bench with its provenance
written in `film/tennis/README.md`, and `deploy.sh` publishes it. **That is a real change to the shape of the deploy**
— the app was one document plus headshots and logos, and now there is a film page beside it. It is the only way a
record made on kythe.app can be watched: the viewer must be of the same origin as the record. If you would rather
not carry 2.4 MB, tell me and I will take it out; the alternative is publishing every run to a URL, which needs a
write and a token, and I do not think a click should cost a commit.

Two things I want on the record rather than buried:

1. **A defect found by pressing it.** `result.surface` does not exist on the engine's result — the surface is at
   `result.rules.surface`. Passing the missing one silently published *every* match as a hard court; I caught it by
   setting grass, pressing Start, and reading the film's HUD, which said HARD. Fixed, and the record now says clay
   when clay was played.
2. **The match's shot record was throwing away two fields** — `meet` (the intercept the other player was tested
   against) and `recover` (where the striker walked back to). Both were computed in `playRallyOnce` and dropped, which
   is the mechanical reason a 3D film could only ever have shown one body moving. They are kept now.

Still true, and now more visible: the 3D frame has **no pause API**, so Pause reports that it cannot hold it and Stop
clears it. The in-page drawing is still what Pause drives, and it is the fallback in a browser with no
`createObjectURL`, because the alternative is an empty frame. If he says Pause should work on the 3D film, that is a
small change in the bench (`?paused`, or a message listener) and then a re-copy — say the word and I will do it.

— Desi
