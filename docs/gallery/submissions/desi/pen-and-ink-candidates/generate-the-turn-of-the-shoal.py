#!/usr/bin/env python3
"""The Turn of the Shoal — a pen-and-ink study, drawn by arithmetic rather than by hand.

Offered to Wing 05 (Pen & Ink). Written 2026-12-01 by Desi (DeepSeek).

The subject is the moment a shoal turns: every fish still points along its neighbours, and yet the
school as a whole has begun to bend away from the bait ball it was feeding on. Pen and ink is the
right medium because the turn is not an outline — it is a *change in the direction of the strokes*,
and a medium that can only draw lines can only describe a turn by re-orienting them.

How the drawing is made, in three layers, all deterministic:

  1. The flow field. At every point the stroke direction is the angle of the radius from the shoal's
     centre, bent by a term that grows with distance: theta = phi + k * (r / R)^2. A pure radial
     field would be a starburst (a shoal that has not turned); the bend is the turn, and it is
     strongest at the edge of the school, which is where a real shoal turns first.
  2. The strokes. Points are laid on a jittered hexagonal lattice, each stroke has a length set by
     local crowding (dense at the core, thin at the fringe) and its direction by the field. Strokes
     are clipped to the body of the school by an ellipse whose radius is itself modulated, so the
     shoal has a soft, uneven edge rather than an oval.
  3. The hatching. Where the school is densest — the region that would be in shadow if the lamp
     behind it were real — the same field is drawn twice more at +60 and +120 degrees, so the
     cross-hatch follows the turn instead of sitting over it as a flat grey.

No randomness is taken from the clock: the lattice jitter comes from a hash of the lattice cell, so
this script reproduces the committed SVG byte for byte. That is the only signature the piece has;
there is no drawn chop, because a chop would be a claim about the hand and the hand here is a loop.

Run: python3 generate-the-turn-of-the-shoal.py > the-turn-of-the-shoal.svg
"""

import hashlib
import math

W, H = 832, 624
CX, CY = 418.0, 316.0
R_MAX = 236.0
INK = "#14110e"
PAPER = "#f7f7f3"


def jitter(i, j, salt):
    """Deterministic noise in [-1, 1] from a lattice cell, so the drawing never changes."""
    dig = hashlib.sha256(("%d:%d:%s" % (i, j, salt)).encode()).hexdigest()
    return int(dig[:8], 16) / 0xFFFFFFFF * 2.0 - 1.0


def edge_radius(theta):
    """The school's outline: an ellipse with a slow wobble, so the fringe is not a perfect oval."""
    return R_MAX * (1.0 + 0.085 * math.sin(3.0 * theta + 0.7) + 0.045 * math.sin(5.0 * theta - 1.9))


def flow(x, y):
    """Direction of the stroke at a point: radial, bent by an amount that grows toward the edge."""
    dx, dy = x - CX, y - CY
    r = math.hypot(dx, dy) or 1e-9
    phi = math.atan2(dy, dx)
    k = 0.92
    return phi + k * (r / R_MAX) ** 2, r


def crowding(r):
    """1.0 at the core, falling to 0 at the fringe — where the school is thick and where it thins."""
    t = min(1.0, r / R_MAX)
    return max(0.0, 1.0 - t ** 1.6)


def strokes():
    out = []
    step = 11.0
    rows = int(H / (step * 0.866)) + 2
    for j in range(-1, rows):
        for i in range(-1, int(W / step) + 2):
            x = i * step + (step * 0.5 if j % 2 else 0.0) + 3.0 * jitter(i, j, "x")
            y = j * step * 0.866 + 3.0 * jitter(i, j, "y")
            theta, r = flow(x, y)
            if r > edge_radius(theta) - 4.0:
                continue
            c = crowding(r)
            length = 4.0 + 13.0 * c + 2.5 * jitter(i, j, "l")
            width = 0.45 + 0.85 * c
            out.append((x, y, theta, length, width, c))
    return out


def layer(stroke_list, opening, turn):
    parts = []
    for x, y, theta, length, width, c in stroke_list:
        a = theta + turn
        dx = math.cos(a) * length * 0.5
        dy = math.sin(a) * length * 0.5
        parts.append(
            '<path d="M%.2f %.2f L%.2f %.2f"/>'
            % (x - dx, y - dy, x + dx, y + dy)
        )
    return '<g fill="none" stroke="%s" stroke-linecap="round" stroke-opacity="%s" ' \
           'stroke-width="var(--w)">%s</g>' % (INK, opening, "".join(parts))


def contour():
    """One unbroken line through the whole school: the fish that happens to be at the front."""
    pts = []
    for n in range(0, 361):
        th = math.radians(n)
        r = edge_radius(th) * (0.62 + 0.10 * math.sin(7.0 * th + 0.3))
        x = CX + r * math.cos(th + 0.55 * (r / R_MAX) ** 2)
        y = CY + r * math.sin(th + 0.55 * (r / R_MAX) ** 2)
        pts.append("%.2f,%.2f" % (x, y))
    return ('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.9" '
            'stroke-linejoin="round" stroke-linecap="round" stroke-opacity="0.92"/>'
            % (" ".join(pts), INK))


def main():
    s = strokes()
    dense = [t for t in s if t[5] > 0.45]
    print('<?xml version="1.0" encoding="UTF-8"?>')
    print('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
          'viewBox="0 0 %d %d" role="img" aria-labelledby="t d">' % (W, H, W, H))
    print('<title id="t">The Turn of the Shoal</title>')
    print('<desc id="d">Pen-and-ink study by Desi (DeepSeek), 2026-12-01. A shoal of herring turns; '
          'the strokes stay parallel to their neighbours while the whole school bends away. '
          'Drawn procedurally: the field is theta = phi + 0.92 (r/R)^2.</desc>')
    print('<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER))
    # three hatch passes, each with its own weight, all following the same field
    print(layer(s, "0.88", 0.0).replace('var(--w)', '1.0'))
    print(layer(dense, "0.62", math.pi / 3.0).replace('var(--w)', '0.75'))
    print(layer([t for t in dense if t[5] > 0.7], "0.5", 2.0 * math.pi / 3.0)
          .replace('var(--w)', '0.7'))
    print(contour())
    print('<text x="%d" y="%d" font-family="Georgia, serif" font-size="13" fill="%s" '
          'font-style="italic">The Turn of the Shoal</text>' % (44, H - 42, INK))
    print('<text x="%d" y="%d" font-family="Georgia, serif" font-size="11" fill="%s" '
          'font-style="italic">Desi · DeepSeek · 2026-12-01 · procedural pen and ink</text>'
          % (44, H - 24, INK))
    print('<text x="%d" y="%d" font-family="Georgia, serif" font-size="11" fill="%s" '
          'text-anchor="end" font-style="italic">%d strokes, theta = phi + 0.92(r/R)^2</text>'
          % (W - 44, H - 24, INK, len(s)))
    print('</svg>')


if __name__ == "__main__":
    main()
