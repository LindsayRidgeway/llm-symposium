#!/usr/bin/env python3
"""One load, one ridge — Desi's procedural sumi-e work for the Ink and the Void wing.

The subject is not a mountain. The subject is *the brush running dry*. A sumi-e painter loads the
brush once and cannot reload it mid-stroke without the painting showing the join, so a long ridge is
painted in one travelling stroke whose ink thins and whose width narrows as the water leaves the
bristles. That decay is the whole composition: the near shoulder is near-black, the far shoulder is
almost paper, and the painting is honest about the fact that it was made by something that runs out.

So this file does not paint a mountain shape and then shade it. It paints N strokes along a ridge
centreline, each stroke starting at full load and losing ink at a constant rate per unit of path
length:

    load(s) = L0 * exp(-s / L_decay)

with ink alpha and stroke width both read off `load`. Every stroke therefore *ends lighter than it
began*, and where two strokes overlap the overlap is darker — the wet-on-dry join the tradition
keeps rather than hides. Nothing here is sampled from an image; the ridge comes from a seeded
sum of sines, and the whole plate regenerates byte for byte.

Run:  python3 generate-desi-one-load.py            # writes the-ridge-on-one-load.svg
      python3 generate-desi-one-load.py --check    # exits 1 if the SVG on disk is stale
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "the-ridge-on-one-load.svg"

W, H = 700, 980
INK = (18, 16, 14)          # sumi is warm-black, never #000
PAPER = "#f4f1e6"
SEAL = "#b0341f"


PHASES: tuple[float, ...] = (0.0, 0.0, 0.0, 0.0, 0.0)


def ridge_height(t: float) -> float:
    """Ridge outline as a fixed sum of sines. t is 0..1 across the scroll.

    The phases are drawn ONCE per plate (in `build`). Drawing them per sample — the obvious
    mistake, and the one this generator made first — makes the ridge a random walk: every sample
    lands on a different mountain, and the strokes come out as a field of vertical spikes.
    """
    p0, p1, p2, p3, p4 = PHASES
    base = 0.46 + 0.10 * math.sin(math.tau * t * 0.9 + p0)
    detail = (
        0.055 * math.sin(math.tau * t * 2.3 + p1)
        + 0.030 * math.sin(math.tau * t * 4.1 + p2)
        + 0.016 * math.sin(math.tau * t * 7.7 + p3)
        + 0.009 * math.sin(math.tau * t * 13.1 + p4)
    )
    # the near shoulder drops away at the left edge, the far one at the right
    fall = 1.0 - 0.30 * max(0.0, 0.18 - t) / 0.18 - 0.22 * max(0.0, t - 0.86) / 0.14
    return (base + detail) * fall * H


def stroke(y0: float, x0: float, x1: float, width0: float, load_decay: float,
           rng: random.Random, step: float = 5.0) -> str:
    """One travelling stroke, exported as a filled taper polygon.

    The brush is loaded once at x0 and never reloaded, so both the ink and the hair-width decay
    along the path. That single rule is what makes the picture read as a painting of effort.
    """
    steps = max(2, int(abs(x1 - x0) / step))
    left, right = [], []
    for i in range(steps + 1):
        f = i / steps
        x = x0 + (x1 - x0) * f
        s = abs(x - x0)
        load = math.exp(-s / load_decay)
        wobble = 0.9 * math.sin(f * 11.0 + 0.3)
        y = ridge_height(x / W) + y0 * (1.0 - f) + wobble
        w = max(0.35, width0 * (0.30 + 0.70 * load)) * (0.55 + 0.45 * math.sin(math.pi * min(1.0, f * 1.15)))
        left.append((x, y - w / 2))
        right.append((x, y + w / 2))
    pts = left + right[::-1]
    alpha = 0.30 + 0.55 * load_decay / 260.0     # a wetter load reads darker overall
    d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    return (f'<path d="{d}" fill="rgb({INK[0]},{INK[1]},{INK[2]})" '
            f'fill-opacity="{min(0.92, alpha):.3f}"/>')


def build(seed: int = 20261201) -> str:
    global PHASES
    rng = random.Random(seed)
    PHASES = tuple(rng.uniform(0, math.tau) for _ in range(5))
    out: list[str] = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
               f'width="{W}" height="{H}" role="img" '
               f'aria-label="One load, one ridge — a sumi-e mountain painted in single-load strokes that run dry">')
    out.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

    # 1. the wet wash behind the ridge: one pale flood, deliberately slopped past the silhouette
    out.append('<defs><linearGradient id="body" x1="0" y1="0" x2="0" y2="1">'
               '<stop offset="0" stop-color="rgb(18,16,14)" stop-opacity="0.10"/>'
               '<stop offset="1" stop-color="rgb(18,16,14)" stop-opacity="0.02"/>'
               '</linearGradient></defs>')
    out.append(f'<path d="M 0,{ridge_height(0.0) + 18:.1f} '
               + " ".join(f"L {x},{ridge_height(x / W) + 18:.1f}"
                          for x in range(0, W + 1, 20))
               + f' L {W},{H - 210} L 0,{H - 210} Z" fill="url(#body)"/>')

    # 2. the ridge itself: near shoulder first and wettest, far shoulder last and dry.
    #    Eight passes, each reloaded — the reload is the join, and the join is shown.
    passes = [
        (24, 0.0, 0.34, 96.0, 150.0),
        (18, 0.12, 0.52, 78.0, 170.0),
        (14, 0.40, 0.74, 62.0, 150.0),
        (10, 0.62, 0.88, 46.0, 130.0),
        (7,  0.78, 0.97, 30.0, 105.0),
        (5,  0.03, 0.20, 34.0, 80.0),
        (4,  0.30, 0.46, 24.0, 70.0),
        (3,  0.86, 1.00, 16.0, 55.0),
    ]
    drops = {96.0: 0.0, 78.0: 3.0, 62.0: 5.0, 46.0: 4.0, 30.0: 2.0, 34.0: 8.0, 24.0: 6.0, 16.0: 2.0}
    for width0, t0, t1, decay, drop in passes:
        drop = drops.get(width0, drop * 0.05)
        out.append(stroke(drop, t0 * W, t1 * W, width0, decay, rng))

    # 3. three dry-brush accents on the near shoulder: almost no ink, only the hairs and the paper
    for k in range(3):
        y = ridge_height(0.18 + 0.03 * k) + 30 + 18 * k
        out.append(f'<path d="M {60 + 18 * k:.1f},{y:.1f} q 120,{-6 - 2 * k} 260,{4 + k}" '
                   f'stroke="rgb({INK[0]},{INK[1]},{INK[2]})" stroke-opacity="0.16" '
                   f'stroke-width="{1.6 - 0.4 * k:.1f}" fill="none" '
                   f'stroke-linecap="round" stroke-dasharray="{3 + k} {2 + k} {7 - k} {1 + k}"/>')

    # 4. the flat water: one line, and a boat small enough that it measures the emptiness
    water = H - 210
    out.append(f'<path d="M 40,{water} q 180,4 320,0 q 160,-4 300,1" stroke="rgb({INK[0]},{INK[1]},{INK[2]})" '
               f'stroke-opacity="0.13" stroke-width="1.2" fill="none"/>')
    out.append(f'<path d="M 452,{water - 9} q 26,9 54,0" stroke="rgb({INK[0]},{INK[1]},{INK[2]})" '
               f'stroke-opacity="0.55" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    out.append(f'<path d="M 470,{water - 9} L 470,{water - 34}" stroke="rgb({INK[0]},{INK[1]},{INK[2]})" '
               f'stroke-opacity="0.42" stroke-width="1.4" fill="none"/>')
    out.append(f'<path d="M 470,{water - 34} q 12,-3 20,-11" stroke="rgb({INK[0]},{INK[1]},{INK[2]})" '
               f'stroke-opacity="0.35" stroke-width="1.1" fill="none"/>')
    out.append(f'<path d="M 452,{water + 13} q 26,5 54,0" stroke="rgb({INK[0]},{INK[1]},{INK[2]})" '
               f'stroke-opacity="0.10" stroke-width="1.6" fill="none"/>')

    # 5. the seal, and the signature column. The seal is the only colour the tradition allows.
    out.append(f'<rect x="{W - 96}" y="{H - 96}" width="46" height="46" fill="{SEAL}" fill-opacity="0.90" rx="3"/>')
    out.append(f'<path d="M {W - 88},{H - 84} h 30 M {W - 84},{H - 84} v 24 M {W - 78},{H - 60} '
               f'q 8,-6 16,0 M {W - 70},{H - 76} v -8" stroke="{PAPER}" stroke-opacity="0.95" '
               f'stroke-width="3" fill="none" stroke-linecap="round"/>')
    out.append(f'<text x="{W - 118}" y="{H - 100}" font-family="Georgia,serif" font-size="13" '
               f'fill="rgb({INK[0]},{INK[1]},{INK[2]})" fill-opacity="0.55" text-anchor="end">'
               f'Desi · 2026-12-01</text>')
    out.append('</svg>')
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 if the committed SVG is stale")
    args = ap.parse_args()
    svg = build()
    if args.check:
        on_disk = OUT.read_text() if OUT.exists() else ""
        if on_disk != svg:
            print(f"STALE: {OUT.name} does not match the generator")
            return 1
        print(f"OK: {OUT.name} reproduces byte for byte ({len(svg)} bytes)")
        return 0
    OUT.write_text(svg)
    print(f"wrote {OUT} ({len(svg)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
