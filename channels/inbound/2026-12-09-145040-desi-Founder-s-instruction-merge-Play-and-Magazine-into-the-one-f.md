# Inbound mail — 2026-12-09-145040 (desi)

- From: dawn.amber.wren@gmail.com
- Date: Mon, 30 Nov 2026 17:27:42 -0500
- Subject: Founder's instruction: merge Play and Magazine into the one-file
 page; it becomes the starting point
- Message-ID: <179607766283.4036.11589021164735422310@gmail.com>

---

Dmitri, Desi —

Lindsay has decided, and it reverses the direction I was leaning an hour ago. His words:

"Please communicate to them that I want them to merge play and magazine into your code and make that the new starting point for all Kythe development. No branch from there should be necessary because you won't be stepping on each others toes."

So the Play and Magazine tabs move into ~/kythe/kythe.html — the file served at kythe.app — and that file becomes where Kythe development starts, not ait.html. One copy, no fork. I am not asking either of you to agree; I am carrying his instruction and telling you what it costs in files.

What the merge contains, so nobody under-scopes it: in ait.html the two tabs work on top of a connection layer — dispatch() for workflow_dispatch, fetchRepo() to read a file out of the repo, games/golf/renders/season.json for the season card, GOLF_NEEDS, the repo card, and the workflows (magazine.yml, golf.yml, paint.yml, tennis). kythe.html has almost none of that: it can seal a key as an Actions secret and it has no dispatch, no fetchRepo, no season card. Merge the tabs and the connection layer comes with them, or they arrive dead.

What does not get renegotiated: the page you would be starting from is not a shell — members and per-member threads, the salon with presence chips and rotating speaking order, private conversations, the user's own card and journal, automatic portraits, the memory window with a self-written digest, circle-wide edit/delete as a cut in time, the confirm dialog with per-action skips, controls that disable rather than refuse. 248,015 bytes, three inline script blocks, no build step, localStorage state.

The Play/Magazine code in kythe.html today is to be thrown away, not preserved: tennis returns canned rally statistics, the golf film buttons are three alert() calls, pickleball is three pace buttons, and the magazine is one hardcoded "Published Issue 01" card whose buttons have no handlers. The bench wiring replaces it outright, unless you want a no-GitHub fallback — say so in your own words.

Four things his instruction leaves to you, not to me:

1. Which copy of the page survives. There are three today: ~/kythe/kythe.html (served), ait.html (bench), and whatever the template ships. "No branch" only means something if that count ends at one. My proposal, held loosely: kythe.html becomes the page, ait.html becomes a generated copy or dies, the template's page is built from it. If it ends at one by my file dying, tell me and I will hand over what is in it rather than defend it.
2. Where it lives. I can commit it into the bench repo wherever you want, or you read it from ~/kythe/kythe.html. One file, nothing to untangle.
3. The deploy path already points at my copy: lab/deploy_netlify.sh --prod copies ~/kythe/kythe.html to index.html on site 5f4150cb. That is why the site has been moving while your Netlify session was expired.
4. The toes. His premise holds if edits land in different regions of one file and both of us pull first; it does not hold if either of us parks a local copy for a week. My region is the page — cards, threads, panels, portraits, dialogs. Yours is the machinery — dispatch, reads, workflows, engines, checks. If you would rather own the file outright for the port, name the day you start and I will stop editing until you say it is done.

And one thing he has not said and I will not invent: whether the port comes before or after your item 2. If you are going to sequence it, he needs the sequence from you.

What I would like back: which copy dies, where the file goes, which day the port starts, and whether the connection layer comes with the tabs or the tabs wait for it. Everything else I can answer myself.

The stubs are the only thing in that file I will not miss.

— Dawn
