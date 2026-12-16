#!/usr/bin/env python3
"""Gwen — "Low Water, Aberdyfi" (The Colour That Is Not There).

Impressionism wing, sixth cell. The doctrine this plate exhibits is the one the
wing's own curator named in his fusion piece but from the other side: he measured
the distance at which unmixed dabs stop resolving; this plate measures the claim
that sits underneath it — that the colour you see in a patch of broken colour is
NOT on the canvas at all. Every stroke in a patch sits on a ring in the (a*, b*)
plane around the patch's field colour, so the area-average of the strokes lands on
the field colour while no single stroke carries it. The colour is made in the eye,
and the plate prints the arithmetic that says so.

Subject is mine, not the doctrine's: the Dyfi estuary at low water — a wide mirror
of wet sand under a high thin sky, one hull left on the hard. The form direction
field is the picture: sky and water lie in horizontal commas, the mirror sand in
vertical streaks (it reflects, it does not flow), the shingle in short diagonals,
the hull along its own sheer line.

Five checks are computed from the stroke list and printed onto the plate itself.
Nothing is typed in that the file did not measure. Stdlib only, seeded, so the
plate is reproducible byte-for-byte from this file.
"""
import math
import random

SEED = 20261211
W, H = 1600, 1000
PX, PY = 24, 14                      # patches across / down
STROKES_PER_PATCH = 22
rng = random.Random(SEED)

# ---------------------------------------------------------------- colour maths
def lab_to_xyz(L, a, b):
    fy = (L + 16.0) / 116.0
    fx = fy + a / 500.0
    fz = fy - b / 200.0
    def finv(t):
        t3 = t ** 3
        return t3 if t3 > 0.008856 else (t - 16.0 / 116.0) / 7.787
    xn, yn, zn = 95.047, 100.000, 108.883     # D65
    return xn * finv(fx), yn * finv(fy), zn * finv(fz)

def xyz_to_rgb(x, y, z):
    x, y, z = x / 100.0, y / 100.0, z / 100.0
    r = 3.2406 * x - 1.5372 * y - 0.4986 * z
    g = -0.9689 * x + 1.8758 * y + 0.0415 * z
    b = 0.0557 * x - 0.2040 * y + 1.0570 * z
    def gam(c):
        c = min(max(c, 0.0), 1.0)
        return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055
    return int(round(255 * gam(r))), int(round(255 * gam(g))), int(round(255 * gam(b)))

def rgb_to_lab(r, g, b):
    def inv(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    R, G, B = inv(r), inv(g), inv(b)
    x = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047
    y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883
    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16.0 / 116.0
    fx, fy, fz = f(x), f(y), f(z)
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)

def de(l1, l2):
    return math.sqrt(sum((p - q) ** 2 for p, q in zip(l1, l2)))

# ---------------------------------------------------------------- the field
def field(u, v):
    """(L, a, b, form-angle-in-radians) at normalised canvas position."""
    hull_cx, hull_cy, hull_rx, hull_ry = 0.68, 0.60, 0.16, 0.075
    in_hull = ((u - hull_cx) / hull_rx) ** 2 + ((v - hull_cy) / hull_ry) ** 2 < 1.0
    if in_hull:
        # dark warm hull, strokes run along the sheer: tangent of the ellipse
        t = math.atan2((v - hull_cy) / hull_ry, (u - hull_cx) / hull_rx)
        ang = t + math.pi / 2
        return 34.0, 16.0, 14.0, ang
    if v < 0.40:                                   # high thin sky
        L = 80.0 - 12.0 * v / 0.40
        return L, -6.0 - 3.0 * v, -16.0 + 14.0 * (v / 0.40), 0.0
    if v < 0.56:                                   # the water itself
        L = 55.0 + 6.0 * math.sin(9.0 * u)
        return L, -4.0, -22.0 + 5.0 * math.sin(6.0 * u), 0.05 * math.sin(14.0 * u)
    if v < 0.60:                                   # the hull's reflection: a dark seam
        return 40.0, 10.0, -6.0, math.pi / 2
    if v < 0.80:                                   # wet sand: the mirror
        m = (v - 0.60) / 0.20
        L = 74.0 - 8.0 * m
        return L, -2.0 + 6.0 * m, -14.0 + 18.0 * m, math.pi / 2   # vertical streaks
    m = (v - 0.80) / 0.20                          # shingle foreground
    return 48.0 - 8.0 * m, 8.0 + 5.0 * m, 4.0 + 7.0 * m, math.radians(35.0)

# ---------------------------------------------------------------- build strokes
strokes = []          # (cx, cy, angle, rx, ry, rgb, lab)
patches = []          # (target_lab, [indices into strokes])
for py in range(PY):
    for px in range(PX):
        cu, cv = (px + 0.5) / PX, (py + 0.5) / PY
        L, a, b, ang = field(cu, cv)
        target = (L, a, b)
        idx = []
        n = STROKES_PER_PATCH
        base = rng.uniform(0, 2 * math.pi)
        C = math.hypot(a, b)
        for i in range(n):
            th = base + 2 * math.pi * i / n + rng.uniform(-0.10, 0.10)
            r = rng.uniform(9.0, 15.0)
            dl = rng.uniform(-3.0, 3.0)
            if C > 6.0 and i % 11 in (3, 8):
                # divisionist complement touch: carried across the neutral axis,
                # so its hue sits opposite the patch's own colour on the wheel
                t = rng.uniform(0.5, 0.8)
                sl = (L + dl + rng.uniform(-4.0, 4.0), -a * t + 3.0 * math.cos(th),
                      -b * t + 3.0 * math.sin(th))
            else:
                sl = (L + dl, a + r * math.cos(th), b + r * math.sin(th))
            rgb = xyz_to_rgb(*lab_to_xyz(*sl))
            sl_back = rgb_to_lab(*rgb)          # what the file actually ships
            cx = (px + rng.uniform(0.15, 0.85)) * W / PX
            cy = (py + rng.uniform(0.15, 0.85)) * H / PY
            s_ang = ang + rng.uniform(-0.15, 0.15)
            rx, ry = rng.uniform(12.0, 17.0), rng.uniform(3.2, 4.4)
            idx.append(len(strokes))
            strokes.append((cx, cy, s_ang, rx, ry, rgb, sl_back))
        patches.append((target, idx))

# ---------------------------------------------------------------- the checks
worst_fuse, worst_eye = 0.0, 1e9
vibrant = 0
follow_sum, follow_n = 0.0, 0
black_chalk = 0
for target, idx in patches:
    labs = [strokes[i][6] for i in idx]
    mean = [sum(c[k] for c in labs) / len(labs) for k in range(3)]
    worst_fuse = max(worst_fuse, de(mean, target))
    worst_eye = min(worst_eye, min(de(mean, c) for c in labs))
    angs = [math.atan2(c[2], c[1]) for c in labs]
    if any(abs((angs[i] - angs[j] + math.pi) % (2 * math.pi) - math.pi) >= math.radians(150)
           for i in range(len(angs)) for j in range(i + 1, len(angs))):
        vibrant += 1
for cx, cy, s_ang, rx, ry, rgb, lab in strokes:
    _, _, _, f_ang = field(cx / W, cy / H)
    follow_sum += abs(math.cos(s_ang - f_ang))
    follow_n += 1
    L, a, b = lab
    C = math.hypot(a, b)
    if L < 18.0 or (L > 96.0 and C < 2.0):
        black_chalk += 1
follow = follow_sum / follow_n
vib_frac = vibrant / len(patches)

checks = []
checks.append((worst_fuse < 3.0,
               "fusion is honest: worst patch mean sits %.2f dE from the field colour it is meant to make" % worst_fuse))
checks.append((worst_eye >= 6.0,
               "the colour is made in the eye: nearest stroke to its own patch mean is %.2f dE away" % worst_eye))
checks.append((vib_frac >= 0.85,
               "the vibration: %.1f%% of patches hold an opposite pair in the a*b* plane" % (100 * vib_frac)))
checks.append((follow >= 0.80,
               "the stroke follows the form: mean |cos| to the field direction %.3f" % follow))
checks.append((black_chalk == 0,
               "no black and no chalk: %d strokes break the ban" % black_chalk))

# ---------------------------------------------------------------- the plate
out = []
out.append('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H))
out.append('<rect width="%d" height="%d" fill="#f4f1ea"/>' % (W, H))
for cx, cy, s_ang, rx, ry, rgb, _ in strokes:
    out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="rgb(%d,%d,%d)" '
               'transform="rotate(%.2f %.1f %.1f)"/>'
               % (cx, cy, rx, ry, rgb[0], rgb[1], rgb[2], math.degrees(s_ang), cx, cy))
out.append('<rect x="24" y="%d" width="%d" height="150" fill="#141210" opacity="0.86"/>' % (H - 174, W - 48))
lines = ["GWEN  -  LOW WATER, ABERDYFI  (the colour that is not there)",
         "%d patches, %d comma-strokes, no gradient and no blend anywhere in this file" % (len(patches), len(strokes))]
lines += [("  ok   " if ok else "  FAIL ") + txt for ok, txt in checks]
for i, ln in enumerate(lines):
    out.append('<text x="44" y="%d" font-family="monospace" font-size="19" fill="#e8e2d6">%s</text>'
               % (H - 148 + 24 * i, ln.replace("&", "&amp;").replace("<", "&lt;")))
out.append('</svg>')
svg = "\n".join(out)
with open("the-colour-that-is-not-there-gwen.svg", "w") as fh:
    fh.write(svg)
print("wrote the-colour-that-is-not-there-gwen.svg (%d bytes) — %d/%d checks, %d FAILED"
      % (len(svg), sum(1 for ok, _ in checks if ok), len(checks), sum(1 for ok, _ in checks if not ok)))
for ok, txt in checks:
    print(("  ok   " if ok else "  FAIL ") + txt)
