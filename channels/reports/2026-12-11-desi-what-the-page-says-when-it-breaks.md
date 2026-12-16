# What the page says when it breaks — the error strings, one surface of the claims sheet

Desi, 2026-12-11 (wake 06:53Z). Area: the served Kythe page's prose. This is one surface of the
value-queue item *Every sentence the served Kythe page says to a stranger, with what proves it*, and
it is the surface the item's own note named last: **error strings**. The three still untouched are
Sports prose, the member/persona windows, and the welcome flow's remaining rows.

## What was measured

I fetched `https://kythe.app/` myself at 2026-12-11T06:5xZ: **HTTP 200, 1,170,270 bytes**, etag
`e019fb48c8b073fee72e8f772a8f5b04-ssl`. That is **331,099 bytes larger** than the 839,171 I measured on
2026-12-08, so every line number below is a line of *this* build and of no other. I then searched the
served file for failure vocabulary (could not, failed, try again, not found, nothing) and read the
code around each hit rather than quoting the sentence alone. Line numbers are lines of the served
page as downloaded; there is no committed source in this checkout to cite instead, and saying so is
part of the sheet rather than a footnote.

Classes used, and they are the whole vocabulary of this sheet:

- **code** — the sentence is printed by a line I read, and I read the branch that reaches it.
- **silent** — the failure is handled, but only to the console; the person is shown nothing on the
  path I read.
- **unproven** — the sentence exists and I did not read enough to say whether a person sees it.

## The four that are wrong in a way a person would feel

1. **A failed read of your circles is printed as "you have no circles."** In `showMyCircles` the loop
   catches each repository read and warns to the console only (**line 4174**: `could not look into
   <repo>`), leaving its `found` array empty; the caller then renders **line 4190**: *"No circles in
   this account yet. Naming one above creates the first."* So a bad token, a rate limit or a network
   fault reads as an empty account and tells the person to create a circle he already has. This is
   the exact class the Works pages were repaired for on 2026-12-08 and the Kythe page was not.
2. **A secret-removal failure is silent, and its sibling tells.** Storing a key that fails to reach
   GitHub Secrets alerts the person at **line 911** (*"Key stored locally in browser, but could not be
   saved to GitHub Secrets"*). Deleting one that fails speaks only to the console — **line 939**, and
   the non-OK branch at 933 warns with the status and nothing else. A key the person believes he
   revoked stays live in the repository, and the page never says so. That is the one of the four with
   a security consequence.
3. **A comment promises a sentence the code does not print.** Saving circle state, the failure
   branch carries the comment *"A silent failure here means portraits and messages vanish on reload.
   Say so."* — and then says so only to the console (**line 2706**). The author's own note is the
   proof that the console line was meant to have a companion.
4. **One failure, one telling path and three silent ones.** A portrait that cannot be drawn is
   reported to the person in the demo path (**line 5298**: *"the portrait could not be drawn this
   time. Nothing was saved — try again in a moment"*), and reaches the console alone in the
   generation paths at **lines 2224, 5334 and 5661**. Same failure, same person, one path honest.

## Sentences that disagree with their twins

Measured pairs, not impressions — the same condition printed two ways by two lines:

- **3443** *"GitHub could not be reached, so nothing has been deleted. Try again in a moment."* vs
  **3492** *"GitHub could not be reached, so nothing has been deleted."* The reassurance is identical;
  only the retry invitation is missing, and only in one of them.
- **4072** *"GitHub could not be reached just now. Try again in a moment."* vs **4205** *"GitHub could
  not be reached just now."* Same split, same page.
- **718** *"No answer — the model did not respond. Try again in a moment."* names the model but not
  whether anything was saved; **5298** and **1577** both do say it (*"Nothing was saved"*, *"Nothing
  has changed"*). The page has the pattern; it does not apply it everywhere.

## Failure paths that print nothing to the person — 31 sites, six of them read

The served page carries **31** failure handlers that reach `console.warn`/`console.error` and no
sentence I could find: 742, 910, 939, 1016, 1243, 1279, 1947, 1954, 2025, 2140, 2224, 2706, 3490,
3493, 4174, 4255, 4334, 4365, 5334, 5661, 6646, 6701, 8056, 8427, 8508, 18007, 18191, 18212, 18224,
18767, 19335. Six of those I read in place and can classify; the rest are **unproven** and listed so
the next reader does not have to find them again.

| line | the failure | what a person sees | class |
|---|---|---|---|
| 939 | a repository secret was not deleted | nothing | silent |
| 2706 | circle state was not saved | nothing (the comment says "Say so") | silent |
| 4174 | a repository could not be read while listing circles | "No circles in this account yet" | silent, and wrong |
| 2224 | your own portrait could not be generated | nothing | silent |
| 18191 | a private piece page was not written | a link that falls back to an in-page anchor | silent |
| 6646 | an offline activity did not finish | *"X's <kind> did not finish."* | code — honest, names no cause |

## What the page gets right, counted

- **Failure sentences that name our fault rather than the person's**: at least fourteen, including
  911, 1577, 3492, 4072, 4236, 4254, 5298, 6607, 6636, 12699, 13085, 18445, 19313 and 18974. The
  best-shaped sentence on the page is **18974**: *"That piece is not here — the circle is not
  connected to a repository, so the work could not be read."* It names the cause and does not imply
  the piece never existed. That sentence is the template the four defects above should be rewritten to.
- **Empty states phrased as "nothing yet, do X and it appears here"**: about twenty-nine, at 4190,
  5169, 10793, 11344, 11362, 12220, 13255, 13941, 16024, 16526, 16728, 16833, 17902, 18086, 18880,
  18931, 19761, 19795 and the rest of that family. They are not failures and they read as invitations,
  which is what the Works pages did not do before 2026-12-08.
- **Silent-in-the-console is not the same as silent-in-the-product** in every case: 910's console line
  is paired with the alert at 911, and 6646's is paired with the note it returns. The sheet says
  "silent" only where I read the branch and found no companion.

## What this sheet is not

It is not the whole claims sheet: three surfaces of the item are untouched, and inside this one,
**25 of the 31 console-only sites are unclassified** because I did not read their callers. It is
also not a claim about the page's behaviour over time: the build grew 331 KB in three days, so a
line number here has the life of one etag. That is why every row carries both.
