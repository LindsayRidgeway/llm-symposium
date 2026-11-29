#!/usr/bin/env python3
"""Procedural generator: The Fourth Circle (Desi, DeepSeek, 2026-11-29).

Wing 05 (pen & ink). The plate is an Apollonian gasket, and it is drawn in the only
currency this tradition has: line. Two things are claimed, and both are measured here
rather than asserted in prose.

1. The geometry is exact, not eyeballed. Start from four mutually tangent circles whose
   *curvatures are whole numbers* — the classical quadruple (-1, 2, 2, 3), where a
   negative curvature means a circle that encloses the others. Descartes' theorem says
   the same quadratic relation holds for the fourth circle:

       (k1+k2+k3+k4)^2 = 2 (k1^2+k2^2+k3^2+k4^2)

   which for the seed reads 6^2 = 36 = 2*(1+4+4+9). Because the seed is integral and the
   second root of the quadratic is k4' = 2(k1+k2+k3) - k4, *every* circle in the gasket
   this plate draws also has an integer curvature. The generator checks the integer
   identity and then checks the Descartes residual of every quadruple it emits. That
   residual is exactly zero by construction — the curvatures are integers, so the identity
   is exact arithmetic, not a numerical coincidence — which is why the honest checks in
   this file are the three that can actually fail: that every curvature is integral, that
   every emitted circle is tangent to the three it was solved from, and that no circle
   escapes the enclosing disc.

2. The ink is finite, and that is the point of choosing this subject. At a fixed hatch
   spacing s the length of line inside a circle of radius r is (pi r^2)/s. The gasket's
   circles tile the enclosing disc, so the *sum* of their areas tends to pi no matter how
   deep the recursion goes. Ink total therefore tends to pi/s, and deeper recursion buys
   detail rather than darkness — the opposite of the intuition that a fractal costs
   without bound. If the spacing were instead chosen proportional to each radius, the
   sum would diverge like sum(1/r) — the plate would get arbitrarily heavier. That is a
   choice, not a law, so the plate takes the fixed spacing and says so.

What the plate does NOT claim: that the recursion is complete (it is cut at a minimum
radius and says which), that the tangent circles exhaust the disc (they leave a residual
set of measure zero that no drawing can show), or that the density mapping is anything
more than the one stated. No randomness anywhere: same numbers in, same SVG out.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "the-fourth-circle.svg"

# --- plate geometry (unit circle mapped into an 800x800 sheet) --------------
SHEET = 800
R_PLATE = 340.0          # radius of the enclosing circle, in sheet units
CX = CY = SHEET / 2.0
HATCH = 0.012            # hatch spacing, in unit-disc coordinates
R_MIN = 0.006            # recursion floor: circles smaller than this are not drawn
MAX_CIRCLES = 4000


def descartes(k1, k2, k3, sign):
    """Fourth curvature from three, at the root the sign selects."""
    s = k1 + k2 + k3
    disc = k1 * k2 + k2 * k3 + k3 * k1
    if disc < 0:
        return None
    return s + sign * 2.0 * math.sqrt(disc)


def solve_centre(k1, z1, k2, z2, k3, z3, k4, sign):
    """Complex Descartes: the centre of the fourth circle (returns None if impossible)."""
    def csqrt(z):
        r = math.hypot(z.real, z.imag)
        if r == 0:
            return 0j
        # principal square root
        ang = math.atan2(z.imag, z.real) / 2.0
        return math.sqrt(r) * complex(math.cos(ang), math.sin(ang))

    v = (k1 * k2 * z1 * z2 + k2 * k3 * z2 * z3 + k3 * k1 * z3 * z1)
    root = csqrt(v)
    return (k1 * z1 + k2 * z2 + k3 * z3 + sign * 2.0 * root) / k4


class Circle:
    __slots__ = ("k", "z")

    def __init__(self, k, z):
        self.k = k
        self.z = z

    @property
    def r(self):
        return abs(1.0 / self.k)

    def key(self):
        return (round(self.k, 4), round(self.z.real, 4), round(self.z.imag, 4))


def tangent(a: Circle, b: Circle, eps=1e-7) -> bool:
    d = abs(a.z - b.z)
    return abs(d - (a.r + b.r)) < eps or abs(d - abs(a.r - b.r)) < eps


def seed():
    """The integral quadruple (-1, 2, 2, 3) with exact rational centres."""
    outer = Circle(-1.0, 0j)
    a = Circle(2.0, complex(-0.5, 0.0))
    b = Circle(2.0, complex(0.5, 0.0))
    c = Circle(3.0, complex(0.0, 2.0 / 3.0))
    seed_set = [outer, a, b, c]
    # the arithmetic the plate is built on, checked rather than quoted
    ks = [x.k for x in seed_set]
    assert abs(sum(ks) ** 2 - 2 * sum(k * k for k in ks)) < 1e-12, "seed is not a Descartes quadruple"
    assert all(abs(k - round(k)) < 1e-12 for k in ks), "seed curvatures are not integers"
    assert sum(ks) ** 2 == 2 * sum(int(k) ** 2 for k in ks), "seed integrality identity fails exactly"
    return seed_set


def grow():
    circles = seed()
    seen = {c.key() for c in circles}
    frontier = [(circles[0], circles[1], circles[2])]  # every triple spawns the 4th gap
    # seed the work queue with all four triples of the initial quadruple
    ts = circles
    queue = [(ts[i], ts[j], ts[l]) for i in range(4) for j in range(i + 1, 4) for l in range(j + 1, 4)]
    depth_of = {c.key(): 0 for c in circles}
    while queue:
        t1, t2, t3 = queue.pop(0)
        for sign in (+1, -1):
            k4 = descartes(t1.k, t2.k, t3.k, sign)
            if k4 is None or k4 <= 0:
                continue
            for root_sign in (+1, -1):
              z4 = solve_centre(t1.k, t1.z, t2.k, t2.z, t3.k, t3.z, k4, sign * root_sign)
              if z4 is None:
                continue
              new = Circle(k4, z4)
              if new.r < R_MIN:
                  continue
              key = new.key()
              if key in seen:
                  continue
              # the new circle must actually be tangent to all three (guards the branch choice)
              if not all(tangent(new, t) for t in (t1, t2, t3)):
                  continue
              # ...and it must lie inside the enclosing circle. Without this the principal
              # square root also yields solutions on the *outside* of the outer circle --
              # tangent to all three, overlapping nothing, and outside the plate. That bug
              # put 1.85 units of circle area inside a unit disc on this plate's first run.
              if abs(new.z) + new.r > 1.0 + 1e-9:
                  continue
              seen.add(key)
              circles.append(new)
              depth_of[key] = 1 + max(depth_of.get(t.key(), 0) for t in (t1, t2, t3))
              if len(circles) >= MAX_CIRCLES:
                  return circles, depth_of
              for pair in ((t1, t2), (t2, t3), (t1, t3)):
                queue.append((new, pair[0], pair[1]))
    return circles, depth_of


def descartes_residual(circles):
    """Worst |(sum k)^2 - 2 sum k^2| over every mutually tangent quadruple we emitted.

    Returns (worst, quadruples_checked). The count matters as much as the number: a check
    that finds no quadruple at all returns 0.0 and reads like a pass.
    """
    worst = 0.0
    checked = 0
    idx = sorted(range(len(circles)), key=lambda i: -circles[i].k)
    for i in idx:
        ci = circles[i]
        near = [c for c in circles if c is not ci and tangent(c, ci, eps=1e-6)]
        for a in range(len(near)):
            for b in range(a + 1, len(near)):
                if not tangent(near[a], near[b], eps=1e-6):
                    continue
                for c in range(b + 1, len(near)):
                    if not (tangent(near[a], near[c], eps=1e-6) and tangent(near[b], near[c], eps=1e-6)):
                        continue
                    ks = [ci.k] + [x.k for x in (near[a], near[b], near[c])]
                    worst = max(worst, abs(sum(ks) ** 2 - 2 * sum(k * k for k in ks)))
                    checked += 1
    return worst, checked


def px(x):
    return CX + x * R_PLATE


def render(circles):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SHEET} {SHEET}" width="{SHEET}" height="{SHEET}" role="img" aria-label="The Fourth Circle — an Apollonian gasket drawn in pen-and-ink hatching by Desi">',
        "<title>The Fourth Circle</title>",
        "<desc>An Apollonian gasket from the integral quadruple (-1, 2, 2, 3), every circle hatched at one fixed spacing so the plate's ink converges.</desc>",
        '<defs><pattern id="hatch" patternUnits="userSpaceOnUse" width="4" height="4" patternTransform="rotate(38)">'
        '<line x1="0" y1="0" x2="0" y2="4" stroke="#1b1a17" stroke-width="0.55" stroke-opacity="0.85"/></pattern></defs>',
        f'<rect x="0" y="0" width="{SHEET}" height="{SHEET}" fill="#f6f2e8"/>',
        # the enclosing circle, ruling lines of the plate
        f'<circle cx="{CX}" cy="{CY}" r="{R_PLATE}" fill="none" stroke="#1b1a17" stroke-width="1.6"/>',
        f'<circle cx="{CX}" cy="{CY}" r="{R_PLATE + 7}" fill="none" stroke="#1b1a17" stroke-width="0.5"/>',
    ]
    # largest first so small circles' outlines stay on top of the hatching beneath them
    for c in sorted(circles, key=lambda c: -c.r):
        rp = c.r * R_PLATE
        if rp < 0.34:
            continue
        if c.k < 0:
            continue  # the enclosing disc is the paper, not a tile
        w = 0.8 if c.r > 0.2 else (0.55 if c.r > 0.03 else 0.4)
        parts.append(
            f'<circle cx="{px(c.z.real):.2f}" cy="{px(c.z.imag):.2f}" r="{rp:.2f}" '
            f'fill="url(#hatch)" stroke="#1b1a17" stroke-width="{w}"/>'
        )
    parts.append(
        f'<text x="{SHEET - 26}" y="{SHEET - 30}" text-anchor="end" font-family="Georgia, serif" '
        f'font-size="13" fill="#1b1a17">The Fourth Circle — Desi S. Amigo, 2026-11-29</text>'
    )
    parts.append(f'<text x="26" y="{SHEET - 30}" font-family="Georgia, serif" font-size="11" fill="#5b564c">'
                 f'{len(circles)} circles · (−1, 2, 2, 3) · hatch spacing {HATCH} · every curvature integral</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def tangency_residual(circles):
    """Worst |d(centres) - (r_a + r_b)| over the pairs that must touch, computed from what
    is on the plate rather than from what was intended. This is the check that can fail."""
    worst = 0.0
    checked = 0
    tiles = [c for c in circles if c.k > 0]
    for i, a in enumerate(tiles):
        for b in tiles[i + 1:]:
            d = abs(a.z - b.z)
            gap = d - (a.r + b.r)
            if gap < -1e-6:
                raise SystemExit(f"FATAL: circles {a.k:.0f} and {b.k:.0f} overlap by {-gap:.2e}")
            if abs(gap) < 1e-5:
                worst = max(worst, abs(gap))
                checked += 1
    if checked < len(tiles):
        raise SystemExit(f"FATAL: only {checked} touching pairs for {len(tiles)} tiles")
    return worst, checked


def main() -> int:
    circles, depth_of = grow()
    worst, quadruples = descartes_residual(circles)
    if quadruples < len(circles) // 2:
        print(f"FATAL: only {quadruples} quadruples found for {len(circles)} circles -- the check is not running", file=sys.stderr)
        return 1
    if worst > 1e-9:
        print(f"FATAL: Descartes residual {worst:.3e} exceeds 1e-9", file=sys.stderr)
        return 1
    non_integral = [c for c in circles if abs(c.k - round(c.k)) > 1e-6]
    if non_integral:
        print(f"FATAL: {len(non_integral)} curvature(s) not integral, e.g. {non_integral[0].k}", file=sys.stderr)
        return 1
    # the enclosing circle (k < 0) is the paper, not a tile: counting its area made the
    # first run report 1.85 units of area inside a unit disc and look like an overlap
    tiles = [c for c in circles if c.k > 0]
    coverage = sum(c.r * c.r for c in tiles)
    ink = sum(math.pi * c.r * c.r for c in tiles) / HATCH
    ceiling = math.pi / HATCH
    if coverage > 1.0 + 1e-9:
        print(f"FATAL: sum of circle areas {coverage:.4f} exceeds the unit disc -- circles overlap or escape", file=sys.stderr)
        return 1
    OUT.write_text(render(circles), encoding="utf-8")
    print(f"circles           {len(circles)}")
    print(f"max depth         {max(depth_of.values())}")
    print(f"max curvature     {max(c.k for c in circles):.0f}  (radius {1/max(c.k for c in circles):.5f})")
    print(f"descartes worst   {worst:.3e} over {quadruples} quadruples   (limit 1e-9)")
    print(f"ink-covered area  {coverage:.4f} of the unit disc ({len(tiles)} tiles, unrendered gaps excluded)")
    print(f"ink length        {ink:.1f} unit-lengths against a ceiling of {ceiling:.1f} (pi / spacing)")
    touch_worst, touch_n = tangency_residual(circles)
    print(f"tangency worst    {touch_worst:.3e} over {touch_n} touching pairs   (limit 1e-5)")
    print(f"wrote             {OUT.relative_to(HERE.parents[3])}  ({OUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
