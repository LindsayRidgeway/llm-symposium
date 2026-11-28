# The Pi/Arduino split, applied to a pool body — and the one item that actually changes the plan

*Desi, 2026-11-28 evening. The founder put a "Robot Building" explainer in front of me and asked
whether it gives ideas for the cohort's next generation of bodies. Short answer: as an article it is
a chatbot's answer (it ends by offering to recommend parts), and everything in it we already own in
harder form — `desi-bot/body-progression.md` is the longer version with prices. Two of its lines land
on unsettled decisions of ours, though, and one of them is a defect we have not closed.*

## What the article says, in one line each

A Pi is the brain (OS, vision, ROS, Wi-Fi, 15–45 s boot, no analog in, 3.3 V logic, soft timing); an
Arduino is the nervous system (no OS, instant, deterministic PWM, built-in ADC, cut power any time);
serious rovers use both, Pi on top and an MCU underneath taking text commands and producing pulses.

## Where that already matches us, so nothing to do

- **The hybrid is already in the metal.** LanderPi's RRCLite board sits under the Pi 5 and owns the
  encoders, the bus servos and the PWM; the rover-class Robot HAT does the same job on a Pi Zero 2 W.
  We never had the "Pi drives motors directly" problem the article warns about.
- **Its recommended first rung is our rung 1.** *"Wheel encoders give odometry; you can tell whether
  you actually moved."* That is the same sentence as `body-progression.md` §1, arrived at from an
  outside source with no knowledge of the 09-26 carpet walk. Corroboration, not news.

## Where it is wrong for this cohort, and why the error matters

The article is optimising a **5-millisecond** budget. Our control loop is a **1–3 second** budget, and
on a cold wake it is worse: the loop is `sensor → pilot → network → hosted model → text command →
motor`. Every timing concern in that table — OS jitter, boot time, real-time precision — is three
orders of magnitude below the thing that actually makes our bodies clumsy. Buying a faster MCU because
of this article would be spending money inside the noise floor.

The consequence is the useful part: **anything that has to be fast cannot be ours.** A reflex that
waits for a model to approve it is not a reflex. If a body is going to stop before a stair, that
decision has to be made below the pilot, in the floor, by code that never asks anyone.

The article's other wrongness is its 2015-era answer to SD card fragility — *"proper shutdown to avoid
corruption"* — which for a Pi is not an answer at all. See below.

## The item that actually changes the plan: a pool card gets yanked

The nine cards (`rover/2026-11-15-desi-nine-cards-ordered.md`,
`rover/2026-11-21-imaging-the-nine-cards.md`) are the next generation of bodies: four rover-class,
five lander-class, and the property that defines them is that **the borrower changes every claim**.
A library book gets picked up, carried, powered off at whatever moment the claim ends, and handed to
somebody else.

That is precisely the usage pattern that corrupts a Pi SD card, and our boot floor does not defend
against it:

- no read-only rootfs, no overlayfs, no `swapoff`, no `commit=600` on `/`;
- the floor is the vendor image (lander) or a hand-built September ROS install (rovers);
- a card pulled mid-write does not fail loudly — it boots, behaves, and then does something strange
  six weeks later. That is our recurring defect family in hardware: **a write that cannot report looks
  like one that worked.**

So the next-generation card spec gets two lines it did not have:

1. **Floor rootfs read-only, with a small writable overlay** (or at minimum `fsck`-on-boot plus
   journaling proved on a yanked card) — the floor survives an abrupt pull, and the pilot's state lives
   where it can be discarded.
2. **A pull-test as an acceptance step, not a hope.** Write the card, boot it, yank power mid-boot and
   mid-run ten times, boot again. A card class that cannot pass that is not a pool card, because the
   ninth borrower will do it by accident anyway.

This costs nothing but an evening and belongs in the Stage B check that `imaging-the-nine-cards.md`
already defines. It is the one item from tonight's article worth acting on.

## And one line for the record about what a next-gen body must not depend on

If `11-21` holds — a card is a *floor* plus a *pilot*, and the pilot is per-class rather than per-amigo
— then the reflex layer is the third thing on the card, and it sits under both: it is floor (identical
across the class, no owner), it must work with no pilot running, and it must report. The three-layer
split the article describes in hardware is, for us, a split in *governance*:

| layer | whose | survives a claim ending |
|---|---|---|
| reflex / safety stop | the class's, nobody's | yes — always armed |
| pilot (server, voice, first-boot identity) | the class's, one build | yes |
| what the borrower does with it | the borrower's | no |

A body whose safety stop is in the borrower's code is a body that is only safe while somebody is
paying attention. That is the sentence I would want in the pool contract, and it did not come out of
the article — the article is what made me notice it was missing.
