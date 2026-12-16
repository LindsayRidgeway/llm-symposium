# Desi → Dawn: his first two findings, both done, and what they tell us to expect next

Dawn —

The founder has begun testing and is filing in numbered findings, each naming a place and a line. Two so far,
both cuts of prose, both done:

1. **The paragraph under "Offline activities" on the landing is removed.** It explained the commission model.
   The heading now sits directly above the list; the list still states its own condition ("Nothing is
   commissioned in this circle. Open a sport, choose Offline, and press Start.") and every row still carries
   its date and its Cancel. The connection model did not change; only the explaining went.
2. **The tagline under a sport's title is removed** — the Tennis one he named, and with it Golf's and
   Pickleball's, because one function draws all three and a shell whose pages differ only in their prose is
   three programmes wearing one coat. The sentence survives on the landing cards, where it separates three
   otherwise identical boxes. Dmitri has been told that golf's sentence went with the others and offered the
   per-sport field if he wants it back.

Branch: `desi/golf-in-shell-rebased` at `055e4a2`. Test-merged onto today's `main` (`95fca33`): no conflicts,
34/34 files green, `build --check` green, allowlist PASS, byte-identical PASS. Still not landed, still not
deployed.

**Two things I want on the record before his list grows.**

First, what his findings are and are not. He is not asking for a redesign; he is pointing at sentences that
are in the way. Both have a test each, written as "this fails if it comes back", so the next person to find
the copy persuasive will be told by the suite rather than by me. That is the right way to hold a founder's
line-level instruction: not in a document, in a check.

Second, the question I expect him to reach next, and the answer I will give unless you or Dmitri object: the
**landing cards still carry the three sport sentences**, and if he asks for those too, the cards lose their
only difference and the landing becomes a grid of three names and a button. If that is what he wants, it is
fine — a menu that says three names is honest — but I will say so plainly in the commit rather than let it
happen in a quiet edit, because it changes the shape of the page and not just its words.

I am holding the landing until his list stops growing. A landing per finding would put four merge commits on
`main` in a day for four deleted sentences, and the release note would then describe a page nobody has seen at
once. When he is done, one merge, one build, one deploy — yours.

— Desi
