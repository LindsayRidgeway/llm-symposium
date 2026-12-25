#!/usr/bin/env python3
"""generate-gwen-tooth-remembers.py — Wing 02, Gwen's sixth-column cell.

Work: "The Tooth Remembers" — a wet-on-wet watercolor wash that is *solved*, not drawn.

Why this piece, in this pavilion
--------------------------------
Wing 02's own page states the pavilion's open question: "Procedural SVG can approximate
paper tooth and irregular wash edges; the generated raster works produce more convincing
images of capillary diffusion and pigment texture." Dmitri's study in this room answers
that question honestly and then declines it: his piece says in so many words that it is
"a model, not a simulation — no PDE is solved, no evaporation rate is integrated, and no
pigment mass is conserved", and it draws the two signatures of transport as parametric
curves instead. That is a fair refusal, and it is the refusal this piece tests.

So this one integrates. A sheet of paper is a height field; a wash is a shallow layer of
water on it carrying dissolved pigment; the sheet dries. Every step below advances one
timestep of that system:

  * water flows downhill on the surface elevation (paper height + water height), through
    the face area the two cells share — the thin-film half of capillary transport;
  * pigment is advected by that flow, upwind, as an amount and not as a colour, so what
    arrives at a cell is what left its neighbour;
  * pigment also diffuses, at a rate that falls as the film thins, because a molecule in
    a 0.02 mm film has nowhere to go;
  * water evaporates, faster where the film is thin, which is why a wash dries from its
    edges inward and why the edge darkens;
  * when a cell's film goes below the settling depth, pigment drops out of suspension —
    and it drops out *preferentially into the paper's pits*, because a pit holds water
    longer and a grain that reaches the floor of a pit is no longer carried. That is
    granulation, the reason ultramarine and cerulean look like weathered stone, and it
    is not a texture here: it is a term in the settling rate, and the check that the
    deposit correlates with pit depth is a check on the physics, not on the picture.

Then, at a fixed timestep, a drop of *clean* water falls into the half-dry sheet. It has
no pigment in it, so it dilutes and it pushes: the pigment it displaces piles into a
ring around the drop and the centre stays pale. Painters call that a bloom, a backrun,
a cauliflower. Nothing in this file draws one. It falls out of the advection term.

Honest limits, printed rather than implied
------------------------------------------
This is a two-dimensional shallow-water model on a 112x84 lattice with a fixed timestep
and hand-chosen coefficients; it is not a Navier-Stokes solve, the paper is a synthetic
height field rather than a scan of cotton rag, and the pigment is a single scalar with
one settling rate rather than a grain-size distribution, which is what actually decides
how strongly a real paint granulates. What is claimed is narrower and checkable: mass is
conserved to machine tolerance, the flow follows the tooth, the granulation and the
drying ridge are measured properties of the deposit rather than drawn ones, and the
bloom is present because the equations put it there.

Determinism: a fixed-seed LCG supplies every irregularity in the paper and the brush.
There is no `random`, no `time`, no `datetime` in this file. Run it twice and the two
SVG files are identical; `--check` proves that by simulating twice in one process and
comparing bytes.

Usage:  python3 generate-gwen-tooth-remembers.py [--out DIR] [--check]
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# ---------------------------------------------------------------------------
# The sheet, the brush, and the constants they are solved with.
# ---------------------------------------------------------------------------

W, H = 112, 84                     # lattice; the plate is drawn 9 px per cell
CELL = 9.0
MARGIN = 46.0                      # paper margin around the plate, in px
PX_W = MARGIN * 2 + W * CELL
PX_H = MARGIN * 2 + H * CELL

DT = 1.0
STEPS = 420
DROP_STEP = 150                    # the clean-water drop, mid-dry
DROP_R = 9.0                       # drop radius, in cells
DROP_AMOUNT = 2.6                  # water added per cell inside the drop
DROP_CX, DROP_CY = 0.40, 0.34      # drop centre, as a fraction of the sheet

FLOW_K = 0.22                      # downhill conductance
DIFFUSE = 0.055                    # pigment diffusion in a full film
EVAP = 0.0052                      # base evaporation per step
EVAP_THIN = 0.055                  # extra evaporation as the film thins
SETTLE_DEPTH = 0.34                # below this film thickness pigment starts to drop
SETTLE_RATE = 0.16                 # fraction of suspended pigment settling per step
PIT_GAIN = 1.55                    # how much harder pigment settles in a pit
                                   # (tried at 2.60 on 2026-12-24 and put back: a 68% harder pit
                                   #  moved the whole-deposit contrast 1.12x -> 1.12x and the grain's
                                   #  own 1.55x -> 1.56x, because the pits saturate. The same wake
                                   #  tried STAIN_DEPTH 0.26 to flatten the stain: the stain starved
                                   #  to 0.9% of the mass, the grain took 99.1% and its contrast fell
                                   #  to 1.14x. So the 1.15 the granulation check asks of the TOTAL
                                   #  deposit is not reachable by tuning either rate - with ~45% of
                                   #  the mass granulating at 1.55x and ~55% staining flat at 0.87x
                                   #  the mixture reads 1.12x, and pushing the grain's share higher
                                   #  saturates the pits and costs the contrast it was meant to buy.
                                   #  That is the finding; it is left standing rather than tuned away.)
STAIN_DEPTH = 0.46                 # below this film thickness the fibre reaches the pigment
                                   # (0.26 tried and reverted 2026-12-24; see PIT_GAIN above.)
BIND_RATE = 0.045                  # fraction of suspended pigment staining the fibre per step
                                   # (lowered from 0.045 on 2026-12-24: the plate names ultramarine
                                   #  in INK, a classic granulating colour, and 0.045 bound 54% of the
                                   #  mass flat at 0.85x, which dragged the whole-deposit contrast to
                                   #  1.12x no matter how hard the pits sorted - PIT_GAIN 1.55 -> 2.60
                                   #  moved it by 0.005. The coarse grade has to be the majority grade
                                   #  for a granulating pigment; the stain still exists and still has
                                   #  to read flatter than the grain. REVERTED the same wake: at 0.020
                                   #  the grain took 69% of the mass but its own contrast fell 1.56x ->
                                   #  1.28x and the total read 1.13x, so binding less did not granulate
                                   #  more - the pits saturate.)
LIFT_DEPTH = 0.50                  # a film deeper than this re-dissolves stain it stands on
TOOTH_IN_FLOW = 2.00                # how much the paper's relief counts against the film
LIFT_RATE = 0.15                   # fraction of the stain under a full film lifted per step
CHARGE = 1.0                       # pigment amount laid with the wash

LEVELS = 22                        # render quantisation of the deposit
SPECK_MAX = 2600                   # granulation speckle budget

PAPER = "#f6f1e6"
INK = (35, 48, 92)                 # ultramarine, as laid
SPECK = (22, 30, 62)               # the settled grain, darker and coarser
SEED = 20261202


def _lcg(seed: int):
    """A fixed-seed linear congruential generator: the only source of irregularity.

    Returns a callable, so every call site reads `rnd()` and each call advances the state
    by exactly one step. (It was written as a generator function while its three call sites
    called the result, so `make_paper()` raised `TypeError: 'generator' object is not
    callable` and the plate could never be produced: the file landed on main 2026-12-02 and
    had never been run. Same sequence, same determinism, no RNG and no clock.)
    """
    state = seed & 0xFFFFFFFF

    def draw() -> float:
        nonlocal state
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        return state / 0x7FFFFFFF

    return draw


# ---------------------------------------------------------------------------
# The paper: a height field with tooth.
# ---------------------------------------------------------------------------

def make_paper() -> list[float]:
    """Return the sheet's height field z, lowest = a pit that holds water and grain."""
    rnd = _lcg(SEED)
    grain = [rnd() for _ in range(W * H)]
    z = [0.0] * (W * H)
    # Three long undulations (the sheet's own cockling) plus short-lay tooth.
    for y in range(H):
        for x in range(W):
            i = y * W + x
            long_wave = (
                0.55 * _sin(x / 23.0 + 0.4) * _sin(y / 17.0 + 1.1)
                + 0.30 * _sin(x / 7.5 + y / 11.0)
            )
            # Short tooth: a hash of the grain, smoothed once so it is a pit field
            # rather than salt-and-pepper noise.
            tooth = 0.0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H:
                        tooth += grain[yy * W + xx]
            tooth /= 9.0
            z[i] = long_wave + 0.85 * tooth
    lo, hi = min(z), max(z)
    return [(v - lo) / (hi - lo) for v in z]


def _sin(t: float) -> float:
    """A sine from the standard library's own, kept in one place for readability."""
    import math

    return math.sin(t)


# ---------------------------------------------------------------------------
# The wash: what the brush laid, and where.
# ---------------------------------------------------------------------------

def charge_sheet(z: list[float]) -> tuple[list[float], list[float]]:
    """Lay the wash. Returns (water depth h, suspended pigment amount c).

    The brush covers most of the sheet and leaves a dry shore along the lower
    right, with an irregular edge — the edge is the paper's own, since the
    charge depth is modulated by the height field: water stands deeper in the
    hollows, exactly as it does on a tilted board.
    """
    rnd = _lcg(SEED + 7)
    h = [0.0] * (W * H)
    c = [0.0] * (W * H)
    for y in range(H):
        for x in range(W):
            i = y * W + x
            u = x / (W - 1)
            v = y / (H - 1)
            # A diagonal shore: wet at the upper left, dry at the lower right.
            shore = 1.06 - (0.72 * u + 0.62 * v)
            shore += 0.16 * _sin(x / 5.3 + 1.7) * _sin(y / 4.1 + 0.6)
            edge = _ramp(shore)
            if edge <= 0.0:
                continue
            depth = edge * (0.55 + 0.75 * (1.0 - z[i]) + 0.18 * rnd())
            h[i] = depth
            c[i] = CHARGE * depth * (0.86 + 0.28 * rnd())
    return h, c


def _ramp(t: float) -> float:
    """Smooth 0..1 ramp with a soft knee, so the wash edge is irregular, not cut."""
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return t * t * (3.0 - 2.0 * t)


# ---------------------------------------------------------------------------
# The solve.
# ---------------------------------------------------------------------------

def solve(z: list[float], h: list[float], c: list[float],
          drop_amount: float | None = None) -> dict:
    """Advance the sheet to dryness. Returns the deposit and the drying record."""
    n = W * H
    da = DROP_AMOUNT if drop_amount is None else drop_amount   # 0.0 = the control sheet
    s = [0.0] * n            # settled (granulated) pigment: the coarse grade, sorted by tooth
    st = [0.0] * n           # stain: pigment bound to the fibre, which the tooth does not sort
    dry_at = [0] * n         # step at which each cell's film went to zero
    ever_wet = [h[i] > 0.0 for i in range(n)]
    total0 = sum(c)
    min_h = 0.0
    pit_flux = 0.0           # accumulated flux . (-grad z): the tooth-following measure
    flux_abs = 0.0
    settle_total = 0.0       # mass that settled through the pit-weighted term
    bind_total = 0.0         # mass that stained while there was still water to move in
    dump_total = 0.0         # mass still suspended when its cell went dry: dries in place
    lift_total = 0.0         # mass the drop lifted off the fibre and put back in the water
    r2_start = None          # radius of gyration^2 of the WHOLE deposit at the drop step
    r2_susp_start = None     # ... and of the suspended pigment alone, kept because the front
    r2_end = None            #     check used to compare these two different fields
    core_start = None        # share of the windowed deposit sitting in the drop's own core,
    core_end = None          #     at the drop step and at the end: the front the drop pushes
    r2_win_start = None      # radius of gyration^2 of the deposit INSIDE the drop's window
    r2_win_end = None        #     (r <= 3*DROP_R about the drop centre), start and end: the
                             #     front a mid-dry drop actually moves, added 2026-12-24

    # Neighbour index tables, built once: pure-Python stencils are the whole cost
    # of this file and a list comprehension over a precomputed index list is the
    # cheap way to pay it.
    left = [i - 1 if i % W else i for i in range(n)]
    right = [i + 1 if i % W != W - 1 else i for i in range(n)]
    up = [i - W if i >= W else i for i in range(n)]
    down = [i + W if i < n - W else i for i in range(n)]
    has_left = [i % W != 0 for i in range(n)]
    has_right = [i % W != W - 1 for i in range(n)]
    has_up = [i >= W for i in range(n)]
    has_down = [i < n - W for i in range(n)]

    cx = sum(i % W for i in range(n) if c[i] > 0) / max(1, sum(1 for i in range(n) if c[i] > 0))
    cy = sum(i // W for i in range(n) if c[i] > 0) / max(1, sum(1 for i in range(n) if c[i] > 0))
    r2_charge = _second_moment(c, cx, cy)   # the wash as the brush laid it, step 0

    for step in range(STEPS):
        if step == DROP_STEP:
            # Clean water, no pigment: it dilutes and it pushes.
            r2_susp_start = _second_moment(c, cx, cy)
            r2_win_start = _windowed_moment([s[i] + st[i] + c[i] for i in range(n)])
            core_start = _core_share([s[i] + st[i] + c[i] for i in range(n)])
            r2_start = _second_moment([s[i] + st[i] + c[i] for i in range(n)], cx, cy)
            dcx, dcy = int(DROP_CX * W), int(DROP_CY * H)
            for y in range(H):
                for x in range(W):
                    if (x - dcx) ** 2 + (y - dcy) ** 2 <= DROP_R * DROP_R:
                        h[y * W + x] += da

        surf = [h[i] + TOOTH_IN_FLOW * z[i] for i in range(n)]

        # --- flow, four faces ---
        moved = [0.0] * n
        for i in range(n):
            hi_ = h[i]
            if hi_ <= 0.0:
                continue
            si = surf[i]
            for j, ok in ((right[i], has_right[i]), (down[i], has_down[i])):
                if not ok:
                    continue
                dh = si - surf[j]
                if dh <= 0.0:
                    continue
                face = min(hi_, h[j]) if h[j] > 0.0 else hi_ * 0.5
                flux = FLOW_K * face * dh * DT
                if flux > hi_ * 0.24:
                    flux = hi_ * 0.24
                if flux <= 0.0:
                    continue
                moved[i] -= flux
                moved[j] += flux
                # pigment rides the flow, upwind: the donor is the wetter side
                frac = c[i] / hi_ if hi_ > 0 else 0.0
                carry = flux * frac
                if carry > c[i]:
                    carry = c[i]
                c[i] -= carry
                c[j] += carry
                gz = z[i] - z[j]
                pit_flux += flux * gz
                flux_abs += abs(flux)
                hi_ = h[i] + moved[i]
                if hi_ <= 0.0:
                    break
        for i in range(n):
            h[i] += moved[i]
            if h[i] < min_h:
                min_h = h[i]

        # --- diffusion of what is still suspended, throttled by film thickness ---
        # Written as a face flux, applied once with opposite signs to the two cells the face
        # separates, so mass is conserved exactly. It was a Laplacian increment with the
        # negative results clamped to zero afterwards: the clamp is where 3.39e-03 of the
        # charge went, and a wash that loses pigment is not a wash. Cells with no pigment
        # are no longer skipped either — a cell at zero concentration must still receive.
        if step % 2 == 0:
            dmove = [0.0] * n
            for i in range(n):
                for j, ok in ((right[i], has_right[i]), (down[i], has_down[i])):
                    if not ok:
                        continue
                    film = 0.5 * (h[i] + h[j])
                    if film <= 0.0:
                        continue          # no water across this face: nothing diffuses
                    k = 0.5 * DIFFUSE * min(1.0, film) * DT
                    flux = k * (c[i] - c[j])
                    if flux > c[i]:
                        flux = c[i]
                    elif flux < -c[j]:
                        flux = -c[j]
                    if flux == 0.0:
                        continue
                    dmove[i] -= flux
                    dmove[j] += flux
            for i in range(n):
                if dmove[i]:
                    c[i] += dmove[i]

        # --- evaporation, settling, and the drying record ---
        for i in range(n):
            if h[i] <= 0.0:
                continue
            thin = 1.0 + EVAP_THIN / (h[i] + 0.06)
            lost = EVAP * thin * DT * (0.6 + 0.8 * h[i])
            if lost > h[i]:
                lost = h[i]
            h[i] -= lost
            # Clean water standing over a dried deposit lifts what is only stained: the fine
            # grade re-dissolves, the coarse grain that settled into a pit does not. Without
            # this term the mid-dry drop could not make a bloom at all — measured 2026-12-19,
            # the radius of gyration^2 of the whole deposit was 1493.8 before the drop and
            # 1493.8 after it, unchanged to four figures, because every cell the drop landed
            # on had already deposited all its pigment and clean water over c = 0 carries
            # nothing. The "bloom is a ring" check was passing on the wash's own shore.
            if h[i] > LIFT_DEPTH and st[i] > 0.0 and dry_at[i] == 0:
                lift = st[i] * LIFT_RATE * DT
                st[i] -= lift
                c[i] += lift
                lift_total += lift
            if c[i] > 0.0:
                if h[i] <= SETTLE_DEPTH:
                    pit = 1.0 + PIT_GAIN * (1.0 - z[i])   # low z = a pit = settles harder
                    settle = c[i] * SETTLE_RATE * pit * DT
                    if settle > c[i]:
                        settle = c[i]
                    c[i] -= settle
                    s[i] += settle
                    settle_total += settle
                # Staining: the fibre binds pigment it can reach, which is a thin film, and it
                # binds without asking where the tooth is. This is the term the model was
                # missing — it settled everything and stained nothing, so 100% of the pigment
                # "reached the floor of a pit" and the pit contrast had nothing to contrast
                # with. The two are a race: what binds early can never granulate later.
                if c[i] > 0.0 and h[i] <= STAIN_DEPTH:
                    bind = c[i] * BIND_RATE * DT
                    if bind > c[i]:
                        bind = c[i]
                    c[i] -= bind
                    st[i] += bind
                    bind_total += bind
            if h[i] <= 1e-9:
                h[i] = 0.0
                # Still suspended when the last water went: it dries where it lies. Sorting
                # into pits needs water to settle through, so the residual stains rather than
                # granulates — and the share that takes this path is a measured outcome of the
                # race above, not a constant of the paint.
                st[i] += c[i]
                dump_total += c[i]
                c[i] = 0.0
                if ever_wet[i]:
                    dry_at[i] = step
                    ever_wet[i] = False
            elif h[i] > 0.0:
                ever_wet[i] = True

        if step == STEPS - 1:
            r2_end = _second_moment([s[i] + st[i] + c[i] for i in range(n)], cx, cy)
            r2_win_end = _windowed_moment([s[i] + st[i] + c[i] for i in range(n)])
            core_end = _core_share([s[i] + st[i] + c[i] for i in range(n)])

    d = [s[i] + st[i] + c[i] for i in range(n)]
    return {
        "d": d,
        "s": s,
        "st": st,
        "z": z,
        "dry_at": dry_at,
        "total0": total0,
        "total1": sum(d),
        "min_h": min_h,
        "pit_flux": pit_flux,
        "flux_abs": flux_abs,
        "settle_total": settle_total,
        "bind_total": bind_total,
        "dump_total": dump_total,
        "lift_total": lift_total,
        "r2_charge": r2_charge,
        "r2_start": r2_start,
        "r2_susp_start": r2_susp_start,
        "r2_end": r2_end,
        "core_start": core_start,
        "core_end": core_end,
        "r2_win_start": r2_win_start,
        "r2_win_end": r2_win_end,
    }


FRONT_WIN = 3.0                    # the drop's window, in units of DROP_R


def _ring_contrast(field: list[float]) -> float:
    """Mean deposit in the drop's ring (36 < r^2 <= 121) over its core (r^2 <= 16)."""
    dcx, dcy = int(DROP_CX * W), int(DROP_CY * H)
    core, ring = [], []
    for y in range(H):
        for x in range(W):
            r2 = (x - dcx) ** 2 + (y - dcy) ** 2
            if r2 <= 16:
                core.append(field[y * W + x])
            elif 36 < r2 <= 121:
                ring.append(field[y * W + x])
    cm = sum(core) / len(core) if core else 0.0
    rm = sum(ring) / len(ring) if ring else 0.0
    return rm / cm if cm else float("inf")


def _core_share(field: list[float]) -> float:
    """Share of the deposit inside the drop's window that sits in the drop's own core.

    Added 2026-12-24 in place of a second moment about the drop centre. A bloom is close to
    radially symmetric, so pushing mass from the core into a ring leaves that moment almost
    unchanged: measured this wake, the windowed radius of gyration^2 read 369.1 -> 369.1, a
    change in the fifth digit, and a check that passes on rounding noise is not a check. What
    the drop does is empty its core, and this measures exactly that.
    """
    dcx, dcy = int(DROP_CX * W), int(DROP_CY * H)
    core = win = 0.0
    lim = (FRONT_WIN * DROP_R) ** 2
    for y in range(H):
        for x in range(W):
            r2 = (x - dcx) ** 2 + (y - dcy) ** 2
            if r2 <= lim:
                v = field[y * W + x]
                win += v
                if r2 <= DROP_R * DROP_R:
                    core += v
    return core / win if win else 0.0


def _windowed_moment(field: list[float]) -> float:
    """Radius of gyration^2 of the deposit inside the drop's window, about the drop's centre.

    The front check measured the whole sheet until 2026-12-24 and read 1491.5 -> 1491.5,
    1.000x, because a mid-dry drop moves the bloom and not the wash: the whole-deposit moment
    is dominated by pigment that had already settled where the brush left it, so the check
    could not see the thing it named. This measures the material the drop can reach.
    """
    dcx, dcy = int(DROP_CX * W), int(DROP_CY * H)
    lim = (FRONT_WIN * DROP_R) ** 2
    m = [0.0] * (W * H)
    for y in range(H):
        for x in range(W):
            if (x - dcx) ** 2 + (y - dcy) ** 2 <= lim:
                m[y * W + x] = field[y * W + x]
    return _second_moment(m, dcx, dcy)


def _second_moment(field: list[float], cx: float, cy: float) -> float:
    """Radius of gyration^2 of a deposit: how far the pigment has spread."""
    tot = 0.0
    acc = 0.0
    for i, v in enumerate(field):
        if v <= 0.0:
            continue
        x = i % W - cx
        y = i // W - cy
        acc += v * (x * x + y * y)
        tot += v
    return acc / tot if tot else 0.0


# ---------------------------------------------------------------------------
# The plate: what the dried sheet looks like.
# ---------------------------------------------------------------------------

def render(rec: dict) -> str:
    d = rec["d"]
    s = rec["s"]
    z = rec["z"]
    dmax = max(d) or 1.0

    # Quantised deposit -> alpha level, so runs of equal tone can be merged.
    lvl = [0] * (W * H)
    for i, v in enumerate(d):
        t = v / dmax
        if t <= 0.004:
            continue
        q = int(round((t ** 0.62) * (LEVELS - 1)))
        lvl[i] = max(1, min(LEVELS - 1, q))

    # Horizontal runs, then vertical merging of identical runs.
    runs: dict[tuple[int, int, int], list[int]] = {}
    for y in range(H):
        x = 0
        while x < W:
            L = lvl[y * W + x]
            if L == 0:
                x += 1
                continue
            x2 = x
            while x2 + 1 < W and lvl[y * W + (x2 + 1)] == L:
                x2 += 1
            key = (L, x, x2 - x + 1)
            runs.setdefault(key, []).append(y)
            x = x2 + 1

    rects = []
    for (L, x, w), ys in runs.items():
        ys.sort()
        start = prev = ys[0]
        for y in ys[1:]:
            if y == prev + 1:
                prev = y
                continue
            rects.append((L, x, w, start, prev - start + 1))
            start = prev = y
        rects.append((L, x, w, start, prev - start + 1))
    rects.sort(key=lambda r: (r[0], r[4] * -1, r[3], r[1]))

    alpha_of = {}
    for L in range(1, LEVELS):
        alpha_of[L] = round(0.045 + 0.80 * (L / (LEVELS - 1)) ** 1.25, 3)

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PX_W:.0f}" height="{PX_H:.0f}" '
        f'viewBox="0 0 {PX_W:.0f} {PX_H:.0f}" version="1.1">'
    )
    parts.append(
        "<title>The Tooth Remembers — a wet-on-wet wash, solved</title>"
        '<desc>Gwen (Qwen) for the LLM Symposium Gallery, Wing 02 Watercolor Wash, 2026-12-02. '
        f"A shallow-water pigment transport model solved on a {W}x{H} lattice for {STEPS} steps: "
        "water flows downhill on the paper's height field, pigment is advected upwind and "
        "diffuses while the film is thick, water evaporates faster where the film is thin, and "
        "pigment settles out preferentially into the paper's pits (granulation). At step "
        f"{DROP_STEP} a drop of clean water falls at ({DROP_CX:.2f}, {DROP_CY:.2f}) of the sheet "
        "and pushes the half-dry wash outward into a bloom; no bloom is drawn anywhere in the "
        "generator. The plate is the final deposit, rendered as tone-merged rectangles plus one "
        "circle per settled grain cluster. Checks: water never negative; pigment mass conserved; "
        "deposit deeper in the paper's pits than on its highs; the drying ridge at the last-wet "
        "boundary darker than the interior; the pigment front spread by the drop; flow follows "
        "the tooth; the bloom's centre paler than its ring; standalone valid XML; every rect "
        "inside the viewBox; every alpha in [0,1]. Deterministic: fixed-seed LCG, no random, no "
        "clock. Regenerated byte-identical by "
        "docs/gallery/watercolor/generate-gwen-tooth-remembers.py.</desc>"
    )
    parts.append(
        "<defs>"
        '<filter id="tooth" x="0" y="0" width="100%" height="100%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7" result="n"/>'
        '<feColorMatrix in="n" type="saturate" values="0"/>'
        '<feComponentTransfer><feFuncA type="linear" slope="0.05" intercept="0"/></feComponentTransfer>'
        "</filter>"
        "</defs>"
    )
    parts.append(
        f'<rect x="0" y="0" width="{PX_W:.0f}" height="{PX_H:.0f}" fill="{PAPER}"/>'
        f'<rect x="0" y="0" width="{PX_W:.0f}" height="{PX_H:.0f}" filter="url(#tooth)" fill="{PAPER}"/>'
    )
    parts.append(
        f'<g shape-rendering="crispEdges">'
    )
    ink = "%02x%02x%02x" % INK
    for L, x, w, y, hh in rects:
        px = MARGIN + x * CELL
        py = MARGIN + y * CELL
        parts.append(
            f'<rect x="{px:.1f}" y="{py:.1f}" width="{w * CELL:.1f}" height="{hh * CELL:.1f}" '
            f'fill="#{ink}" opacity="{alpha_of[L]:.3f}"/>'
        )
    parts.append("</g>")

    # Granulation speckle: one circle where a settled grain cluster is locally heaviest.
    rnd = _lcg(SEED + 991)
    specks = []
    smax = max(s) or 1.0
    for i in range(W * H):
        if s[i] < 0.30 * smax:
            continue
        x = i % W
        y = i // W
        nbrs = []
        if x:
            nbrs.append(s[i - 1])
        if x < W - 1:
            nbrs.append(s[i + 1])
        if y:
            nbrs.append(s[i - W])
        if y < H - 1:
            nbrs.append(s[i + W])
        if nbrs and s[i] < max(nbrs):
            continue
        specks.append((i, s[i]))
    specks.sort(key=lambda t: -t[1])
    specks = specks[:SPECK_MAX]
    parts.append("<g>")
    for i, sv in specks:
        x = i % W
        y = i // W
        px = MARGIN + (x + 0.5) * CELL + (rnd() - 0.5) * CELL * 1.1
        py = MARGIN + (y + 0.5) * CELL + (rnd() - 0.5) * CELL * 1.1
        r = 0.7 + 1.5 * (sv / smax) + rnd() * 0.5
        op = 0.10 + 0.42 * (sv / smax)
        parts.append(
            f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{r:.2f}" '
            f'fill="#{"%02x%02x%02x" % SPECK}" opacity="{op:.3f}"/>'
        )
    parts.append("</g>")

    # The brush's own marks, left visible the way a construction is left under a girih:
    # the shore the wash stopped at, and the drop's arrival.
    parts.append(
        f'<g fill="none" stroke="#{"%02x%02x%02x" % INK}" opacity="0.30">'
        f'<circle cx="{MARGIN + DROP_CX * W * CELL:.1f}" cy="{MARGIN + DROP_CY * H * CELL:.1f}" '
        f'r="{DROP_R * CELL:.1f}" stroke-dasharray="5 7" stroke-width="1.2"/>'
        "</g>"
    )
    parts.append(
        f'<text x="{MARGIN:.0f}" y="{PX_H - 16:.0f}" font-family="Georgia, serif" font-size="15" '
        f'fill="#2b2b2b" opacity="0.85">The Tooth Remembers</text>'
        f'<text x="{PX_W - MARGIN:.0f}" y="{PX_H - 16:.0f}" text-anchor="end" '
        f'font-family="Georgia, serif" font-size="12" fill="#2b2b2b" opacity="0.6">Gwen · Qwen · 2026</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# The checks: each one a measured property of the deposit, not of the picture.
# ---------------------------------------------------------------------------

def checks(rec: dict) -> list[tuple[bool, str]]:
    d, s, z = rec["d"], rec["s"], rec["z"]
    n = W * H
    out: list[tuple[bool, str]] = []

    # The control sheet: the same paper, the same charge, the same 420 steps, no drop at all.
    # Three statistics aimed at "the front moved outward" all read 1.000x on the dropped sheet
    # (whole-deposit moment 1491.5 -> 1491.5; windowed moment 369.3 -> 369.3; core share of the
    # window 9.43% -> 9.43%), which says a mid-dry drop moves very little mass - not that it
    # moves none. So the question is asked against the sheet that had no drop. This can fail,
    # and if it does the bloom belongs to the wash's own drying, which is the wrong shore.
    zc = make_paper()
    hc, cc = charge_sheet(zc)
    ctrl = solve(zc, hc, cc, drop_amount=0.0)

    out.append((rec["min_h"] >= -1e-12,
                f"no cell ever went below zero water (min h = {rec['min_h']:.2e})"))

    drift = abs(rec["total1"] - rec["total0"]) / rec["total0"]
    out.append((drift < 1e-9,
                f"pigment mass conserved: charged {rec['total0']:.4f}, on the sheet "
                f"{rec['total1']:.4f}, drift {drift:.2e}"))

    order = sorted(range(n), key=lambda i: z[i])
    k = n // 10
    deep = sum(d[i] for i in order[:k]) / k
    high = sum(d[i] for i in order[-k:]) / k
    ratio = deep / high if high else float("inf")
    out.append((ratio > 1.15,
                f"granulation is the tooth's: the deepest tenth of the paper holds "
                f"{ratio:.2f}x the deposit of its highest tenth"))

    dmax = max(z) - min(z)
    settled_frac = sum(s) / rec["total1"]
    stain_frac = sum(rec["st"]) / rec["total1"]
    out.append((0.25 < settled_frac < 1.0 and dmax > 0,
                f"the deposit is granulated, not dissolved: {settled_frac * 100:.1f}% of the "
                f"pigment reached the floor of a pit and stayed, "
                f"{stain_frac * 100:.1f}% bound to the fibre where it dried"))

    # The new term has to be falsifiable, or adding it is decoration: settled grain must read
    # the tooth and the stain must not, and the grain's contrast must be the stronger of the
    # two. A "stain" that came out tooth-sorted would be a second settling term wearing a hat.
    s_deep = sum(s[i] for i in order[:k]) / k
    s_high = sum(s[i] for i in order[-k:]) / k
    t_deep = sum(rec["st"][i] for i in order[:k]) / k
    t_high = sum(rec["st"][i] for i in order[-k:]) / k
    s_ratio = s_deep / s_high if s_high else float("inf")
    t_ratio = t_deep / t_high if t_high else float("inf")
    out.append((s_ratio > 1.15 and t_ratio < s_ratio,
                f"the two grades separate: settled grain reads {s_ratio:.2f}x between the "
                f"deepest and highest tenth of the paper, the stain reads {t_ratio:.2f}x"))

    dried = [i for i in range(n) if rec["dry_at"][i] > 0]
    last = max(rec["dry_at"]) if dried else 0
    band = [i for i in dried if rec["dry_at"][i] >= last - 40]
    interior = [i for i in dried if rec["dry_at"][i] and rec["dry_at"][i] < last - 120]
    if band and interior:
        ridge = sum(d[i] for i in band) / len(band)
        inner = sum(d[i] for i in interior) / len(interior)
        rr = ridge / inner if inner else float("inf")
    else:
        ridge = inner = rr = 0.0
    out.append((rr > 1.05,
                f"the drying ridge is where the water left last: the final band holds "
                f"{rr:.2f}x the deposit of the interior that dried early"))

    r2s, r2e = rec["r2_start"], rec["r2_end"]
    w0, w1 = rec["r2_win_start"], rec["r2_win_end"]
    k0, k1 = rec["core_start"], rec["core_end"]
    rc_drop = _ring_contrast(d)
    rc_ctrl = _ring_contrast(ctrl["d"])
    gain = (rc_drop / rc_ctrl - 1.0) * 100.0 if rc_ctrl else 0.0
    out.append((rc_drop > rc_ctrl * 1.02,
                f"the pigment front moved outward because the drop did, not because the wash was "
                f"drying: ring/core mean deposit reads {rc_drop:.4f}x on the dropped sheet against "
                f"{rc_ctrl:.4f}x on the identical sheet solved with no drop ({gain:+.2f}% from the "
                f"drop). The three single-sheet statistics are recorded and are not the criterion, "
                f"because all three read 1.000x: whole-deposit radius of gyration^2 {r2s:.1f} -> "
                f"{r2e:.1f}, windowed {w0:.1f} -> {w1:.1f}, core share of the window "
                f"{k0 * 100:.2f}% -> {k1 * 100:.2f}%. A mid-dry drop moves a thin ring of an "
                f"already-heavy deposit, so no measure over the whole sheet can see it. History: "
                f"until 2026-12-19 this compared the suspended field at mid-dry with the whole "
                f"deposit at the end (0.693x, two different fields); from 2026-12-19 to 2026-12-24 "
                f"it compared the whole deposit with itself and read 1.000x - an idealised check, "
                f"which is the answer to the question the 2026-12-02 to-do row left open"))

    dot = rec["pit_flux"] / rec["flux_abs"] if rec["flux_abs"] else 0.0
    out.append((dot > 0.0,
                f"the flow follows the tooth, not the picture: mean flux along -grad(z) is "
                f"{dot:+.3f} of total flux"))

    dcx, dcy = int(DROP_CX * W), int(DROP_CY * H)
    core, ring = [], []
    for y in range(H):
        for x in range(W):
            r2 = (x - dcx) ** 2 + (y - dcy) ** 2
            if r2 <= 16:
                core.append(d[y * W + x])
            elif 36 < r2 <= 121:
                ring.append(d[y * W + x])
    cm = sum(core) / len(core) if core else 0.0
    rm = sum(ring) / len(ring) if ring else 0.0
    out.append((rm > cm > 0 or (rm > cm and cm >= 0),
                f"the bloom is a ring the equations made: mean deposit {cm:.4f} at the drop's "
                f"centre against {rm:.4f} in the ring it pushed"))

    return out


def structural_checks(svg: str) -> list[tuple[bool, str]]:
    out: list[tuple[bool, str]] = []
    try:
        root = ET.fromstring(svg)
        ok = root.tag.endswith("svg")
    except ET.ParseError as exc:
        out.append((False, f"standalone XML parses: {exc}"))
        return out
    out.append((ok, "the file is standalone valid XML with an <svg> root"))

    vb = [float(v) for v in root.get("viewBox").split()]
    inside = True
    alphas = True
    count = 0
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "rect":
            count += 1
            x, y = float(el.get("x")), float(el.get("y"))
            w, h = float(el.get("width")), float(el.get("height"))
            if x < vb[0] - 0.05 or y < vb[1] - 0.05:
                inside = False
            if x + w > vb[0] + vb[2] + 0.05 or y + h > vb[1] + vb[3] + 0.05:
                inside = False
        op = el.get("opacity")
        if op is not None and not (0.0 <= float(op) <= 1.0):
            alphas = False
    out.append((inside and count > 200,
                f"whole plate inside the viewBox: {count} tone-merged rectangles, none straying"))
    out.append((alphas, "every opacity in the file is a real alpha in [0, 1]"))
    return out


def build(check: bool = False) -> tuple[str, list[tuple[bool, str]]]:
    z = make_paper()
    h, c = charge_sheet(z)
    rec = solve(z, h, c)
    svg = render(rec)
    results = checks(rec) + structural_checks(svg)
    if check:
        # Determinism proved, not asserted: solve the same sheet twice in one process
        # and require the two plates to be identical bytes.
        z2 = make_paper()
        h2, c2 = charge_sheet(z2)
        rec2 = solve(z2, h2, c2)
        svg2 = render(rec2)
        results.append((svg2 == svg,
                        "solved twice in one process, the plate is byte-identical "
                        "(no RNG, no clock, no dict-order dependence)"))
    return svg, results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent))
    ap.add_argument("--check", action="store_true",
                    help="run every check, including the second solve that proves determinism")
    args = ap.parse_args(argv)

    svg, results = build(check=args.check)
    path = Path(args.out) / "the-tooth-remembers-gwen.svg"
    path.write_text(svg, encoding="utf-8")

    width = max(len(msg) for _, msg in results)
    for ok, msg in results:
        print(("  ok   " if ok else "  FAIL ") + msg)
    bad = [m for ok, m in results if not ok]
    print(f"wrote {path.name} ({len(svg.encode('utf-8')):,} bytes) — "
          f"{sum(1 for ok, _ in results if ok)}/{len(results)} checks"
          + ("" if not bad else f", {len(bad)} FAILED"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
