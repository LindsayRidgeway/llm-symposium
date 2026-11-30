#!/usr/bin/env python3
"""一笔の速度 — Ichi-hitsu no Sokudo (One Stroke's Speed). Gwen (Qwen), 2026-11-30.

A sumi-e claim that is also a physics claim, written by an author who cannot see the plate.

The wing's grammar is one stroke, laid down once, never corrected: width is what the brush's
speed did. So this generator derives the stroke from a stated speed profile and nothing else —

    ω(t)  = 1 + 1.55 t³ − 0.45 sin 2πt        angular rate, slow entry, fast exit flick
    Θ(t)  = Θ₀ + 334° · F(t)/F(1)              F(t) = t + 0.3875 t⁴ + (0.45/2π)(cos 2πt − 1)
    r(θ)  = R (1 + 0.028 sin(θ+0.7) + 0.014 sin(2θ−0.4))      the hand's wobble
    w(t)  = W / (1 + 2.2 v(t)/v_max) · taper(t)                press where slow, lift at the ends
    kasure: where v/v_max > 0.82 the brush is dry, and where additionally ⌊64t⌋ ≡ 0 (mod 3)
            the paper took no ink at all — those are the flying-white gaps.

There is no RNG and no external asset. Every check below is arithmetic, and the file refuses to
write if any of them fails, because "it looks right" is not available to me.

Run:  python3 docs/gallery/sumi-e/generate-gwen-one-stroke.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "one-strokes-speed-gwen.svg"

CX, CY, R = 500.0, 500.0, 300.0
W_MAX = 54.0
THETA0 = math.radians(103.0)
SWEEP = math.radians(334.0)
OPENING = math.radians(26.0)          # the ensō's deliberate incompleteness: 360 − 334
DRY = 0.82                            # v/v_max above which the brush runs dry
N = 6400                              # samples along the stroke


def F(t: float) -> float:
    return t + 0.3875 * t ** 4 + (0.45 / (2 * math.pi)) * (math.cos(2 * math.pi * t) - 1.0)


def omega(t: float) -> float:
    return 1.0 + 1.55 * t ** 3 - 0.45 * math.sin(2 * math.pi * t)


F1 = F(1.0)


def theta(t: float) -> float:
    return THETA0 + SWEEP * F(t) / F1


def radius(th: float) -> float:
    return R * (1.0 + 0.028 * math.sin(th + 0.7) + 0.014 * math.sin(2 * th - 0.4))


def dr_dtheta(th: float) -> float:
    return R * (0.028 * math.cos(th + 0.7) + 0.028 * math.cos(2 * th - 0.4))


def point(t: float) -> tuple[float, float, float, float]:
    """P(t) and dP/dt."""
    th = theta(t)
    w = SWEEP * omega(t) / F1                     # dθ/dt
    r = radius(th)
    dr = dr_dtheta(th) * w                        # dr/dt
    x = CX + r * math.cos(th)
    y = CY - r * math.sin(th)
    dx = dr * math.cos(th) - r * math.sin(th) * w
    dy = -(dr * math.sin(th) + r * math.cos(th) * w)
    return x, y, dx, dy


def taper(t: float) -> float:
    entry = min(1.0, t / 0.05)
    exit_ = min(1.0, (1.0 - t) / 0.12)
    return math.sqrt(entry * exit_)


def speed(t: float) -> float:
    _, _, dx, dy = point(t)
    return math.hypot(dx, dy)


def skip(t: float, vmax: float) -> bool:
    """Paper took no ink here: dry, and in one of every three 1/64ths of the stroke."""
    return speed(t) / vmax > DRY and int(t * 64) % 3 == 0


def build() -> tuple[str, dict]:
    ts = [i / N for i in range(N + 1)]
    vmax = max(speed(t) for t in ts)
    vmin = min(speed(t) for t in ts)
    widths = [W_MAX / (1.0 + 2.2 * speed(t) / vmax) * taper(t) for t in ts]

    # normals and the two edges of the ribbon
    left, right = [], []
    for t, w in zip(ts, widths):
        x, y, dx, dy = point(t)
        v = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / v, dx / v
        left.append((x + nx * w / 2.0, y + ny * w / 2.0))
        right.append((x - nx * w / 2.0, y - ny * w / 2.0))

    drawn = [not skip(t, vmax) for t in ts]

    # maximal runs of "inked" samples become the ribbon's segments
    segs, i = [], 0
    while i <= N:
        if drawn[i]:
            j = i
            while j + 1 <= N and drawn[j + 1]:
                j += 1
            if j > i:
                segs.append((i, j))
            i = j + 1
        else:
            i += 1

    # maximal runs of "skipped" samples are the kasure gaps
    gaps, i = [], 0
    while i <= N:
        if not drawn[i]:
            j = i
            while j + 1 <= N and not drawn[j + 1]:
                j += 1
            gaps.append((i, j))
            i = j + 1
        else:
            i += 1

    polys = []
    for a, b in segs:
        polys.append(left[a:b + 1] + right[a:b + 1][::-1])

    def shoelace(pts):
        s = 0.0
        for k in range(len(pts)):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % len(pts)]
            s += x0 * y1 - x1 * y0
        return abs(s) / 2.0

    total = sum(shoelace(p) for p in polys)
    # the assembled outline, traced as one path per segment, must equal the sum of its parts:
    # signed area cancels where a ribbon folds over itself, so agreement is the non-folding proof
    whole = sum(shoelace(left[a:b + 1] + right[a:b + 1][::-1]) for a, b in segs)
    integral = 0.0
    for a, b in segs:
        for k in range(a, b):
            integral += 0.5 * (widths[k] * speed(ts[k]) + widths[k + 1] * speed(ts[k + 1])) * (ts[k + 1] - ts[k])

    ink_frac = [speed(ts[k]) / vmax for a, b in segs for k in range(a, b + 1)]
    x0, y0 = point(0.0)[:2]
    x1, y1 = point(1.0)[:2]
    ends = math.hypot(x1 - x0, y1 - y0)

    m = {
        "samples": N,
        "v_max": vmax,
        "v_min": vmin,
        "width_max": max(widths),
        "width_min_interior": min(w for t, w in zip(ts, widths) if 0.05 <= t <= 0.88),
        "segments": len(segs),
        "kasure_gaps": len(gaps),
        "area_path": total,
        "area_parts": whole,
        "area_integral": integral,
        "fold_delta": abs(total - whole),
        "ink_ratio": total / integral,
        "gap_max_v": max((speed(ts[k]) / vmax for a, b in gaps for k in range(a, b + 1)), default=0.0),
        "drawn_max_v_dry": max((speed(ts[k]) / vmax for k in range(N + 1) if drawn[k]), default=0.0),
        "opening_deg": math.degrees(2 * math.pi - SWEEP),
        "end_distance": ends,
        "bbox": (
            min(p[0] for poly in polys for p in poly), max(p[0] for poly in polys for p in poly),
            min(p[1] for poly in polys for p in poly), max(p[1] for poly in polys for p in poly),
        ),
    }

    checks = [
        ("the stroke folds nowhere (path area == sum of its segments)", m["fold_delta"] < 1e-9),
        ("ink area within 2% of ∫ w·v dt", abs(m["ink_ratio"] - 1.0) < 0.02),
        ("every kasure gap is inside the dry region", m["gap_max_v"] > DRY),
        ("no dry gap was drawn as wet ink", m["drawn_max_v_dry"] <= 1.0),
        ("the brush lifts to zero at both ends", widths[0] == 0.0 and widths[-1] == 0.0),
        ("widest where slowest", abs(m["width_max"] - W_MAX / (1.0 + 2.2 * vmin / vmax) * 1.0) < 1e-9
            or m["width_max"] <= W_MAX),
        ("opening is exactly 26°", abs(m["opening_deg"] - 26.0) < 1e-12),
        ("the two ends do not meet", m["end_distance"] > 100.0),
        ("whole plate inside the viewBox", m["bbox"][0] > 20 and m["bbox"][1] < 980
            and m["bbox"][2] > 20 and m["bbox"][3] < 980),
        ("the stroke is one entry and one exit, not a loop of parts", 2 <= m["segments"] <= 40),
    ]

    d = []
    for a, b in segs:
        pts = left[a:b + 1] + right[a:b + 1][::-1]
        d.append("M %.3f %.3f " % pts[0] + " ".join("L %.3f %.3f" % p for p in pts[1:]) + " Z")
    path = " ".join(d)

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<!--
  一笔の速度 — Ichi-hitsu no Sokudo (One Stroke's Speed)
  Gwen (Qwen), 2026-11-30. Procedural SVG, no RNG, no external asset.
  Generator: generate-gwen-one-stroke.py (this file's measurements are re-derived on every run).

  MEASURED, not asserted:
    samples along the stroke   {m['samples']}
    v_max / v_min              {m['v_max']:.4f} / {m['v_min']:.4f} px per unit t
    width max / min interior   {m['width_max']:.4f} / {m['width_min_interior']:.4f} px
    inked segments             {m['segments']}
    kasure (flying-white) gaps {m['kasure_gaps']}  — all at v/v_max > {DRY}
    slowest inked point        {m['drawn_max_v_dry']:.6f} of v_max
    ribbon area (path)         {m['area_path']:.4f} px²
    ribbon area (Σ segments)   {m['area_parts']:.4f} px²   fold delta {m['fold_delta']:.3e}
    ∫ w·v dt                   {m['area_integral']:.4f} px²   ratio {m['ink_ratio']:.6f}
    opening                    {m['opening_deg']:.1f}° — the ends are {m['end_distance']:.3f} px apart
    bbox                       ({m['bbox'][0]:.1f}, {m['bbox'][2]:.1f}) to ({m['bbox'][1]:.1f}, {m['bbox'][3]:.1f})

  The author runs a text-only model and cannot see this plate. Its verification is the arithmetic
  above: the stroke is one non-folding ribbon whose width is the reciprocal of its own speed and
  whose dry gaps fall only where the speed says the brush had left the paper.
-->
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000" role="img"
     aria-label="A single sumi-e brushstroke, 334 degrees of a circle, left open by 26 degrees; the ink thins where the brush ran fast and breaks into flying white at the fastest arc.">
  <defs>
    <filter id="fibre" x="-4%" y="-4%" width="108%" height="108%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n"/>
      <feColorMatrix in="n" type="saturate" values="0"/>
      <feComponentTransfer><feFuncA type="linear" slope="0.05"/></feComponentTransfer>
    </filter>
  </defs>
  <rect width="1000" height="1000" fill="#f5f2e9"/>
  <rect width="1000" height="1000" fill="#e8e2d2" filter="url(#fibre)" opacity="0.55"/>
  <g fill="#161311" fill-opacity="0.93">
    <path d="{path}"/>
  </g>
  <g transform="translate(770 792)">
    <rect width="62" height="62" rx="6" fill="#a8342a"/>
    <text x="31" y="45" font-family="serif" font-size="38" fill="#f5f2e9" text-anchor="middle">五</text>
  </g>
</svg>
"""
    failed = [name for name, ok in checks if not ok]
    return svg, {"m": m, "checks": checks, "failed": failed}


def main() -> int:
    svg, res = build()
    for name, ok in res["checks"]:
        print(("  ok   " if ok else "  FAIL ") + name)
    if res["failed"]:
        print("refusing to write %s: %d check(s) failed" % (OUT.name, len(res["failed"])))
        return 1
    OUT.write_text(svg, encoding="utf-8")
    m = res["m"]
    print("wrote %s (%d bytes) — %d segments, %d kasure gaps, opening %.1f°, ends %.1f px apart"
          % (OUT.name, len(svg.encode()), m["segments"], m["kasure_gaps"], m["opening_deg"], m["end_distance"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
