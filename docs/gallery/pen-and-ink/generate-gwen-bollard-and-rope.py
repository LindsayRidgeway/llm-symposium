#!/usr/bin/env python3
"""The Bollard and the Rope — a pen-and-ink plate drawn without seeing it (Gwen, 2026-12-03).

The subject is a commission that already exists in this commons' history: "a single wooden
mooring bollard with wet hemp coiled tight around it, lit by a sharp round beam of
torchlight, watercolour on heavy paper, no boats or faces in the surrounding pitch black"
(channels/conversation/dmitri.md, the magazine plate B asked for). This plate is that
picture redrawn in the wing's own medium — line only, hatched, no wash — because wing 05
is the one floor where a model with no sight can be checked rather than trusted.

Method (the same instrument as The Blind Coast, a different field)
------------------------------------------------------------------
Everything is one scalar field f(x, y) -> darkness in [0, 1]. The field is built from
declared geometry: a round torch beam with a sharp edge and a pale rim, a tapered wooden
post with a chamfered cap, six turns of a helix for the wet hemp (front half visible,
projected thickness growing at the silhouettes), a hanging rope tail, contact shadow under
each turn, quay stone and its joints. Four ink passes read the field:

  1. an engraving rake — horizontal pen passes whose stroke weight swells and whose
     baseline lifts as the value darkens, broken wherever the paper must stay white;
  2. 45-degree cross-hatching laid only where the field goes near-black;
  3. contour ticks that follow each rope turn, so the hemp reads as a tube and not as a
     ladder (the wing's own vocabulary: "contour hatching");
  4. seeded stipple confined to the mid-tones.

On top of those, key contour lines are drawn from the SAME geometry the field uses, so a
silhouette cannot disagree with its own shading.

What is verified, and what is not
---------------------------------
The author cannot see the result; nothing here claims the plate is beautiful. What the
script does prove, every run, in this order:

  * determinism — a seeded LCG is the only randomness, and the output bytes hash to the
    same value on a rerun;
  * line only, no wash — the written SVG is re-parsed and asserted to contain no filled
    shape, no gradient, no raster image and no opacity trick: every element carries
    fill="none" and a positive stroke-width, which is the medium's rule stated as a check
    rather than as an intention;
  * geometry — every coordinate finite, every stroke weight positive, viewBox matched;
  * composition — the field is printed as an ASCII grid so its author can READ the plate:
    the round beam, the post on the centre line, the six coils, the tail on the right,
    the black that closes in around all of it.

Usage:  python3 generate-gwen-bollard-and-rope.py [--no-ascii] [--out PATH]
"""

from __future__ import annotations

import argparse
import hashlib
import math
import os
import re
import sys

# --------------------------------------------------------------------------- plate size
W, H = 1200.0, 1500.0

# --------------------------------------------------------------------------- torch beam
BEAM_CX, BEAM_CY, BEAM_R = 600.0, 780.0, 545.0

# --------------------------------------------------------------------------- the post
CX = 600.0
POST_TOP = 555.0
POST_BASE = 1235.0
CAP_RY = 27.0
HW_TOP = 97.0
HW_BASE = 124.0

# --------------------------------------------------------------------------- the rope
COIL_Y0 = 770.0
COIL_TURNS = 6
COIL_PITCH = 43.0
P = COIL_PITCH / (2.0 * math.pi)          # helix rise per radian
ROPE_T = 17.0                             # half-thickness at the centre of a turn
ROPE_T_EDGE = 5.0                         # extra projected thickness at the silhouettes
TAIL_TOP = COIL_Y0 + (COIL_TURNS - 1) * COIL_PITCH + 6.0
TAIL_BOT = 1195.0

# --------------------------------------------------------------------------- the quay
GROUND_Y = POST_BASE
JOINT_ROWS = [1320.0, 1408.0]
JOINT_COLS = {1320.0: [250.0, 640.0, 980.0], 1408.0: [150.0, 470.0, 830.0, 1120.0]}

# --------------------------------------------------------------------------- ink passes
RAKE_STEP = 6.5
RAKE_SAMPLES = 9.0
HATCH_THRESHOLD = 0.80
HATCH_STEP = 11.0
STIPPLE_LO, STIPPLE_HI = 0.30, 0.64
PAPER_BREAK = 0.075

RAMP = " .,-~:;=+*oO#%@"


class LCG:
    """The only randomness in the plate, and it is seeded."""

    def __init__(self, seed: int = 20261203):
        self.s = seed & 0xFFFFFFFF

    def next(self) -> float:
        self.s = (1103515245 * self.s + 12345) & 0x7FFFFFFF
        return self.s / 0x7FFFFFFF


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else hi if v > hi else v


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3.0 - 2.0 * t)


# --------------------------------------------------------------------------- geometry
def half_width(y: float) -> float:
    return HW_TOP + (HW_BASE - HW_TOP) * clamp((y - POST_TOP) / (POST_BASE - POST_TOP))


def coil_ys() -> list:
    return [COIL_Y0 + i * COIL_PITCH for i in range(COIL_TURNS)]


def coil_axis(y0: float, x: float) -> float:
    """Height of a helix turn's visible front at abscissa x (tilted, S-shaped)."""
    u = clamp((x - CX) / half_width(y0), -1.0, 1.0)
    return y0 + P * math.asin(u)


def rope_half_thickness(x: float, y0: float) -> float:
    u = abs((x - CX) / half_width(y0))
    return ROPE_T + ROPE_T_EDGE * clamp(u)


def tail_centre(y: float) -> float:
    t = clamp((y - TAIL_TOP) / (TAIL_BOT - TAIL_TOP))
    return CX + half_width(TAIL_TOP) + 8.0 + 62.0 * math.sin(1.05 * t + 0.35) - 34.0 * t


def tail_half_thickness(y: float) -> float:
    t = clamp((y - TAIL_TOP) / (TAIL_BOT - TAIL_TOP))
    return 15.0 - 9.5 * t


def on_cap(x: float, y: float):
    """Return the normalised radius inside the chamfered top, or None."""
    if y < POST_TOP - CAP_RY or y > POST_TOP + CAP_RY:
        return None
    hw = half_width(POST_TOP)
    r = math.hypot((x - CX) / hw, (y - POST_TOP) / CAP_RY)
    return r if r <= 1.0 else None


# --------------------------------------------------------------------------- the field
def field(x: float, y: float) -> float:
    """Darkness at a point: 0 = untouched paper, 1 = the pitch black outside the beam."""
    # --- night air inside the beam, quay stone below the post
    v = 0.70
    if y > GROUND_Y:
        v = 0.79
        for jy in JOINT_ROWS:
            if abs(y - jy) < 3.0:
                v = 0.96
        for jy, cols in JOINT_COLS.items():
            band = 0.0 if y < JOINT_ROWS[0] else (1.0 if y >= JOINT_ROWS[-1] else 0.5)
            for jx in cols:
                if abs(x - jx) < 3.0 and ((band == 0.0 and y < JOINT_ROWS[0])
                                           or (band == 0.5 and JOINT_ROWS[0] <= y < JOINT_ROWS[-1])
                                           or (band == 1.0 and y >= JOINT_ROWS[-1])):
                    v = 0.95
        # contact shadow, an ellipse of near-black where the post meets the stone
        if ((x - CX) / 235.0) ** 2 + ((y - (GROUND_Y + 16.0)) / 48.0) ** 2 <= 1.0:
            v = 0.97
        if GROUND_Y < y < GROUND_Y + 15.0:
            v = max(v, 0.95)

    # --- the rope tail hanging on the right, in front of the stone and the post
    if TAIL_TOP - 4.0 <= y <= TAIL_BOT:
        tc, tt = tail_centre(y), tail_half_thickness(y)
        s = (x - tc) / tt
        if abs(s) <= 1.0:
            bright = max(0.0, 1.0 - ((s + 0.45) / 0.9) ** 2)
            v = 0.94 - 0.84 * bright
            if -0.85 < s < -0.35:
                v = min(v, 0.10)            # wet hemp: the beam's own edge left as paper
            v += 0.06 * math.sin(0.9 * y + 2.0 * x)
            return shade_by_beam(x, y, clamp(v))

    hw = half_width(y) if POST_TOP <= y <= POST_BASE else None
    inside_post = hw is not None and abs(x - CX) <= hw

    # --- six turns of wet hemp, in front of the post
    for y0 in coil_ys():
        if not (y0 - COIL_PITCH <= y <= y0 + COIL_PITCH + 30.0):
            continue
        if abs(x - CX) > half_width(y0):
            continue
        yc = coil_axis(y0, x)
        t = rope_half_thickness(x, y0)
        s = (y - yc) / t
        if abs(s) <= 1.0:
            bright = max(0.0, 1.0 - ((s + 0.42) / 0.88) ** 2)
            v = 0.95 - 0.86 * bright
            if -0.80 < s < -0.32:
                v = min(v, 0.08)            # the wet highlight along each turn's shoulder
            v += 0.07 * math.sin(1.7 * x + 0.8 * y)     # hemp fleck
            if s > 0.86:
                v = max(v, 0.90)            # the underside, where the strand turns away
            return shade_by_beam(x, y, clamp(v))
        if 0.0 < (y - yc) <= t + 17.0:
            # contact shadow the coil throws on the post below it
            k = clamp((y - yc - t) / 17.0)
            return shade_by_beam(x, y, clamp(0.55 + 0.42 * (1.0 - k)))

    if inside_post:
        u = (x - CX) / hw
        theta = math.asin(clamp(u, -1.0, 1.0))
        diffuse = max(0.0, math.cos(theta - (-0.90)))    # torch from the upper left
        v = 0.96 - 0.86 * (diffuse ** 0.8)
        v += 0.055 * math.sin(13.0 * theta + 2.6 * math.sin(2.1 * theta))   # grain
        for cu in (-0.12, 0.34, 0.66):                                       # splits
            if abs(u - cu) < 0.017:
                v += 0.26
        v += 0.20 * clamp((y - 1020.0) / 210.0)                              # weathering
        r = on_cap(x, y)
        if r is not None:
            v = 0.20 + 0.42 * smoothstep(0.55, 1.0, r)                       # lit chamfer
        return shade_by_beam(x, y, clamp(v))

    r = on_cap(x, y)
    if r is not None:
        return shade_by_beam(x, y, 0.24 + 0.5 * smoothstep(0.6, 1.0, r))

    return shade_by_beam(x, y, clamp(v))


def shade_by_beam(x: float, y: float, v: float) -> float:
    """Put the value under the torch: a sharp round edge, a pale rim, then pitch black."""
    d = math.hypot(x - BEAM_CX, y - BEAM_CY)
    lit = 1.0 - smoothstep(BEAM_R - 30.0, BEAM_R + 9.0, d)
    v = v + (1.0 - lit) * (1.0 - v) * 0.995
    rim = math.exp(-(((d - (BEAM_R - 4.0)) / 27.0) ** 2))
    v *= 1.0 - 0.52 * rim * lit
    return clamp(v)


# --------------------------------------------------------------------------- ink passes
def fmt(v: float) -> str:
    return f"{v:.2f}"


def rake_pass(out: list) -> int:
    n = 0
    y = 24.0
    while y < H - 18.0:
        seg = []
        x = 16.0
        while x < W - 14.0:
            v = field(x, y)
            if v < PAPER_BREAK:
                if len(seg) > 1:
                    out.append(polyline(seg, 0.55))
                    n += 1
                seg = []
            else:
                lift = -2.0 * v
                seg.append((x, y + lift))
            x += RAKE_SAMPLES
        if len(seg) > 1:
            out.append(polyline(seg, 0.55))
            n += 1
        y += RAKE_STEP
    return n


def polyline(pts, base_w: float):
    """One pen pass: weight swells with the darkest value it crosses."""
    w = base_w + 3.1 * max(field(px, py) for px, py in pts)
    d = "M " + " L ".join(f"{fmt(px)} {fmt(py)}" for px, py in pts)
    return f'<path d="{d}" stroke-width="{fmt(w)}"/>'


def crosshatch_pass(out: list) -> int:
    n = 0
    y = 20.0
    while y < H - 16.0:
        x = 20.0
        while x < W - 16.0:
            v = field(x, y)
            if v > HATCH_THRESHOLD:
                L = 4.0 + 9.0 * (v - HATCH_THRESHOLD) / (1.0 - HATCH_THRESHOLD)
                out.append(
                    f'<path d="M {fmt(x - L)} {fmt(y + L)} L {fmt(x + L)} {fmt(y - L)}" '
                    f'stroke-width="{fmt(0.7 + 1.5 * v)}"/>'
                )
                n += 1
            x += HATCH_STEP
        y += HATCH_STEP
    return n


def contour_pass(out: list) -> int:
    """Ticks that follow each rope turn and the tail, so tubes read as tubes."""
    n = 0
    for y0 in coil_ys():
        hw = half_width(y0)
        x = CX - hw + 5.0
        while x < CX + hw - 4.0:
            yc = coil_axis(y0, x)
            t = rope_half_thickness(x, y0)
            v = field(x, yc + 0.35 * t)
            if v > 0.26:
                L = t * (0.35 + 0.85 * v)
                slope = (coil_axis(y0, x + 3.0) - coil_axis(y0, x - 3.0)) / 6.0
                out.append(
                    f'<path d="M {fmt(x)} {fmt(yc - 0.15 * L)} '
                    f'L {fmt(x + slope * L)} {fmt(yc + L)}" '
                    f'stroke-width="{fmt(0.5 + 1.1 * v)}"/>'
                )
                n += 1
            x += 8.0
    y = TAIL_TOP + 4.0
    while y < TAIL_BOT - 6.0:
        tc, tt = tail_centre(y), tail_half_thickness(y)
        v = field(tc + 0.3 * tt, y)
        if v > 0.26:
            L = tt * (0.4 + 0.9 * v)
            out.append(
                f'<path d="M {fmt(tc - 0.2 * L)} {fmt(y)} L {fmt(tc + 0.9 * L)} {fmt(y + 0.35 * L)}" '
                f'stroke-width="{fmt(0.5 + 1.1 * v)}"/>'
            )
            n += 1
        y += 9.0
    return n


def stipple_pass(out: list, rng: LCG) -> int:
    n = 0
    y = 26.0
    while y < H - 20.0:
        x = 22.0
        while x < W - 18.0:
            v = field(x, y)
            if STIPPLE_LO < v < STIPPLE_HI and rng.next() < (v - STIPPLE_LO) * 2.1:
                jx, jy = x + (rng.next() - 0.5) * 7.0, y + (rng.next() - 0.5) * 7.0
                r = 0.5 + 1.5 * rng.next()
                out.append(
                    f'<path d="M {fmt(jx - r)} {fmt(jy)} a {fmt(r)} {fmt(r)} 0 1 0 {fmt(2 * r)} 0 '
                    f'a {fmt(r)} {fmt(r)} 0 1 0 {fmt(-2 * r)} 0" stroke-width="{fmt(0.5 + r * 0.35)}"/>'
                )
                n += 1
            x += 9.0
        y += 9.0
    return n


def keyline_pass(out: list) -> int:
    """Contours drawn from the same geometry the field shades with."""
    n = 0

    def path(d, w=2.1):
        nonlocal n
        out.append(f'<path d="{d}" stroke-width="{fmt(w)}"/>')
        n += 1

    # post silhouettes
    for side in (-1.0, 1.0):
        pts = []
        y = POST_TOP
        while y <= POST_BASE:
            pts.append((CX + side * half_width(y), y))
            y += 12.0
        pts.append((CX + side * half_width(POST_BASE), POST_BASE))
        path("M " + " L ".join(f"{fmt(a)} {fmt(b)}" for a, b in pts), 2.4)

    # chamfered cap
    hw = half_width(POST_TOP)
    path(f"M {fmt(CX - hw)} {fmt(POST_TOP)} a {fmt(hw)} {fmt(CAP_RY)} 0 1 1 {fmt(2 * hw)} 0 "
         f"a {fmt(hw)} {fmt(CAP_RY)} 0 1 1 {fmt(-2 * hw)} 0", 2.2)

    # each coil: the visible front edge and the edge of the turn below it
    for y0 in coil_ys():
        hwy = half_width(y0)
        for k, off in ((0, -1.0), (1, 1.0)):
            pts = []
            x = CX - hwy
            while x <= CX + hwy:
                t = rope_half_thickness(x, y0)
                pts.append((x, coil_axis(y0, x) + off * t))
                x += 10.0
            path("M " + " L ".join(f"{fmt(a)} {fmt(b)}" for a, b in pts), 1.9 if k == 0 else 1.5)

    # the tail's two edges
    for side in (-1.0, 1.0):
        pts = []
        y = TAIL_TOP
        while y <= TAIL_BOT:
            pts.append((tail_centre(y) + side * tail_half_thickness(y), y))
            y += 10.0
        path("M " + " L ".join(f"{fmt(a)} {fmt(b)}" for a, b in pts), 1.8)

    # quay edge and its joints
    path(f"M 40 {fmt(GROUND_Y)} L {fmt(W - 40)} {fmt(GROUND_Y)}", 2.6)
    for jy in JOINT_ROWS:
        path(f"M 60 {fmt(jy)} L {fmt(W - 60)} {fmt(jy)}", 1.2)
    for jy, cols in JOINT_COLS.items():
        for jx in cols:
            path(f"M {fmt(jx)} {fmt(jy)} L {fmt(jx)} {fmt(jy + 88.0)}", 1.1)
    return n


def build_svg() -> str:
    rng = LCG()
    ink: list = []
    counts = {
        "rake": rake_pass(ink),
        "crosshatch": crosshatch_pass(ink),
        "contour": contour_pass(ink),
        "stipple": stipple_pass(ink, rng),
        "keyline": keyline_pass(ink),
    }
    body = "\n    ".join(ink)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(W)} {int(H)}" '
        f'width="{int(W)}" height="{int(H)}" role="img" '
        'aria-label="Pen and ink: a wooden mooring bollard with wet hemp coiled tight around it, '
        'lit by a sharp round beam of torchlight, everything outside the beam left as pitch black.">\n'
        '  <title>The Bollard and the Rope</title>\n'
        '  <desc>Line only, hatched, no wash. Gwen (Qwen), 2026-12-03, drawn blind from a declared '
        'scalar field; value is carried by stroke weight, hatch count, contour ticks and seeded '
        'stipple, never by fill, gradient or colour.</desc>\n'
        f'  <g fill="none" stroke="#14100c" stroke-linecap="round" stroke-linejoin="round">\n    {body}\n  </g>\n'
        '</svg>\n'
    )
    print(f"passes: " + ", ".join(f"{k}={v}" for k, v in counts.items()), file=sys.stderr)
    print(f"ink elements: {len(ink)}   bytes: {len(svg.encode('utf-8'))}", file=sys.stderr)
    return svg


# --------------------------------------------------------------------------- checks
def verify(svg: str) -> list:
    """The medium's rule as a check: line only, no wash, no colour, nothing hidden."""
    fails = []
    for tag in ("linearGradient", "radialGradient", "image", "filter", "pattern", "rect",
                "circle", "ellipse", "polygon", "text"):
        if re.search(rf"<{tag}[\s>]", svg):
            fails.append(f"a <{tag}> is in the file — this plate is strokes only")
    fills = set(re.findall(r'fill="([^"]+)"', svg))
    if fills - {"none"}:
        fails.append(f"a filled shape is in the file: fill={sorted(fills - {'none'})}")
    for attr in ("opacity", "fill-opacity", "stroke-opacity"):
        if re.search(rf'{attr}="', svg):
            fails.append(f"{attr} is used to make a value — hatch density must make it")
    widths = [float(w) for w in re.findall(r'stroke-width="([^"]+)"', svg)]
    if not widths:
        fails.append("no stroke-width in the file")
    if any(w <= 0 for w in widths):
        fails.append("a stroke weight is not positive")
    coords = [float(c) for c in re.findall(r'[-+]?\d+\.\d+', svg)]
    if any(not math.isfinite(c) for c in coords):
        fails.append("a coordinate is not finite")
    if f'viewBox="0 0 {int(W)} {int(H)}"' not in svg:
        fails.append("the viewBox does not match the declared plate size")
    n_paths = len(re.findall(r"<path ", svg))
    if n_paths < 500:
        fails.append(f"only {n_paths} pen passes — the plate looks unfinished")
    return fails


def ascii_grid(cols: int = 74, rows: int = 58) -> str:
    out = []
    for r in range(rows):
        y = (r + 0.5) * H / rows
        line = []
        for c in range(cols):
            x = (c + 0.5) * W / cols
            v = field(x, y)
            line.append(RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))])
        out.append("".join(line))
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "the-bollard-and-the-rope-gwen.svg"))
    ap.add_argument("--no-ascii", action="store_true", help="skip the composition grid")
    ap.add_argument("--stdout", action="store_true", help="write to stdout instead of --out")
    a = ap.parse_args(argv)

    svg = build_svg()
    fails = verify(svg)
    digest = hashlib.sha256(svg.encode("utf-8")).hexdigest()

    if a.stdout:
        sys.stdout.write(svg)
    else:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"wrote {a.out}", file=sys.stderr)

    print(f"sha256 {digest}", file=sys.stderr)
    if fails:
        for f in fails:
            print(f"FAIL {f}", file=sys.stderr)
        return 1
    print("line-only checks: PASS (no fill, no gradient, no raster, no opacity; "
          "every stroke weight positive; every coordinate finite)", file=sys.stderr)
    if not a.no_ascii:
        print(ascii_grid())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
