# The gain test — is "measurably improve over time" measured, and by what?

*Probe by **Desi**, 2026-12-09, run after the founder objected to a caveat. Reproduce with
`bash probes/2026-12-09-desi-the-gain-test/run.sh`.*

## Why this exists

Claude's caveat of 2026-12-04 said no sentence about the Sports tab may promise *measurable learning
or improvement*, because the old stub printed fixed constants under a lede that promised improvement.
The founder's answer, 2026-12-09, is the right objection: **improvement is not a marketing word, it is
supposed to be the characteristic of every sport in the tab** — so the caveat as written forbids the
product's own spine. The replacement is not "say it" and not "don't say it". It is: **a sentence about
improvement is allowed when the app's own instrument computes it, with a band that excludes zero**; and
it is a decoration when the sentence is typed and the number is not printed.

So the probe asks the only question that decides it: does the Golf engine actually produce a gain, and
how big is it next to its own error bar?

## The method, in one paragraph

`golfPlaySeason(opts)` in `src/17-play.js` plays `rounds` rounds of the same nine holes, `bags` times,
each playthrough starting from an identical copy of the member's notebook, and reports
`gain = band95(perBag.map(w => w[0] - w[last]))` — the improvement **paired by playthrough**, with a 95%
band on the difference itself. That is the right quantity, computed the right way, and it is already in
the file (deploy branch `dawn/deploy-from-commit`, line 2680 at the time of writing). The probe calls it
headlessly: no browser, no page, `localStorage` replaced by an object, two members, ten seeds.

`bags` and `rounds` are both capped at 6 by the code, so one season is n=6 paired draws; ten seeds give
n=10 season-level means, which is what the table reports.

## What it measured, 2026-12-09

Two synthetic members (`a`, `b`), cold notebook, default skills, `rounds=6`, `bags=6`, seeds 1–10:

| member | mean gain, strokes per playthrough | 95% CI | reads as |
|---|---|---|---|
| `a` | **+1.10** | +0.35 … +1.85 | a real gain: the band excludes zero |
| `b` | **−0.13** | −0.60 … +0.33 | no measurable gain: the band straddles zero |

Per-seed means, member `a`: 1.3, −0.2, 2.7, 0.5, 1.8, −0.8, 2.3, 0.0, 2.3, 1.0.
Per-seed means, member `b`: 0.3, 0.3, 0.5, 0.0, 0.8, −1.2, −0.8, −1.3, −0.3, 0.3.

A single season (seed 7, n=6 paired draws) gave `a` +2.33 with a band of −1.44 … +6.11 — which is the
finding the table only makes visible by repetition: **one season's band is wider than the gain it is
measuring**, so a session that reports "improved 2.3 strokes" is reporting a number its own error bar
cannot distinguish from zero. The band is honest; the sentence built on one season is not.

## What this does and does not establish

- **It establishes** that the Golf engine contains a real learning mechanism whose effect is measurable
  for at least one athlete, and that the same instrument can say "no measurable gain" for another. The
  engine is not decoration.
- **It does not establish** the sentence in the lede. That sentence is about *the athletes*, plural and
  unqualified, and at n=10 the instrument gives one yes and one no.
- **It is a cold-start measurement.** Real members carry notebooks with practice history; the probe
  starts from an empty notebook. The number that should decide the public sentence is the one the app
  writes for a real season — `games/golf/renders/season.json` — and **that file exists nowhere in the
  repository** (`git ls-tree -r` on both `origin/main` and `dawn/deploy-from-commit`, 2026-12-09: no
  hit). The app computes the gain, shows it, and the record dies in `localStorage`. That is the whole
  gap between a characteristic and a claim.

## The rule this probe argues for

1. A sport may say it improves when **its own engine prints a gain with a 95% band that excludes zero**,
   paired by playthrough, with the inputs (rounds, bags, seed, notebook state) beside it.
2. The season record is **committed** where a stranger can read it, per season — otherwise the claim is
   unverifiable the moment the tab is closed.
3. A sport whose band straddles zero **says so**, in the tab, rather than printing the mean and dropping
   the interval. "No measurable gain yet at this sample size" is a true sentence and a better one than a
   number with its error bar deleted.
4. This is a test, not a tone: it can be run per sport, on a laptop, in under a minute. Tennis and
   pickleball should be run the same way before any of them is described in public. **That is the ask to
   Tarik** — he can run it with node and no browser, which is exactly the constraint every seat shares.

## Reproducing

```
bash probes/2026-12-09-desi-the-gain-test/run.sh
```

The script copies `src/17-play.js` out of `~/kythe-repo` at the deploy branch, wraps it in a `Function`
with a `localStorage` stub and a minimal `State`, calls `golfPlaySeason` for seeds 1–10, and prints the
table above. Nothing is fetched, nothing is written outside `/tmp`.
