"""Builds cabin.glb for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4 (3.0L Hurricane HO):
- Crew Cab interior shell, carpet, headliner, pillars, door trim panels, and rear cab wall
  (adapted from the unchanged DT Crew Cab geometry in ram-1500-2023/interior.py, without the
  2023 48 V eTorque rear-wall battery).
- Limited Black / Ebony Red trim palette, 14.4 in portrait Uconnect 5 touchscreen, 12 in TFT
  digital instrument cluster, full-length floor console, sculpted steering wheel and column.
- Glove compartment door, tension tether, HVAC air-inlet housing (adapted from door_and_air.py),
  cabin air filter cover, and pleated N95+Bio cabin air filter.
- Front quilted leather bucket seats (Black / Ebony Red), under-passenger-seat jack/tool access
  cover, capless emergency refueling funnel, and 60/40 folding split recline rear seats.

No LiDAR scan yet: dimensions and internal placements are procedural estimates fitted to the
published Crew Cab exterior envelope; no claims of exact factory part locations.

Run from the repo root:
    /home/hermes/.local/venvs/garage-bpy/bin/python car-src/ram-1500-2027/interior.py OUT_FOLDER
Writes OUT_FOLDER/cabin.glb."""
import functools
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes
from shapes import *  # noqa: F403, E402

cut = functools.partial(shapes.cut, first='MANIFOLD')
OUT = sys.argv[1]
FLOOR = 6.55

# Limited Black / Ebony Red interior materials
soft = ebony_leather
hard = m.material('dash_lower', (.048, .048, .052), 0, .68)
piano = gloss_black
silver = m.material('dash_silver', (.55, .56, .58), .7, .32)
seat_base = ebony_leather
seat_insert = ebony_red
carpet = m.material('carpet', (.032, .032, .035), 0, 1.0)
headliner_mat = m.material('headliner', (.14, .14, .15), 0, .95)  # Limited dark headliner
screen = m.material('screen', (.01, .014, .02), .1, .08)
white = m.material('marks', (.8, .82, .85), 0, .5)
belt = m.material('belt_web', (.05, .05, .055), 0, .8)
trim_dark = m.material('trim_dark', (.028, .028, .03), 0, .75)
hvac_case_mat = m.material('hvac_case', (.04, .04, .044), 0, .65)

alone = lambda name, *a: put(name, *a, twin=False)
unit = lambda d: V(*d) / np.linalg.norm(V(*d))
E = (0, 0, -1)                                               # toward the rear, to the driver


def slab(outline, z, thick, mat, tilt=0.0, y0=None):
    """An outline (x, y) as a plate that faces the driver at z and leans forward by `tilt` per unit up from y0."""
    y0 = outline[0][1] if y0 is None else y0
    lean = lambda y: (y - y0) * tilt
    return loft('tool', [[(x, y, z + d + lean(y)) for x, y in outline] for d in (0, thick)], mat)


def rect(x0, x1, y0, y1, r=.1):
    return round_off([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)


def ringed(r0, r1, p, d, depth, mat, n=40):
    """A flat ring around a point, facing d."""
    p, d = V(*p), unit(d)
    s = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1)))
    c = np.cross(d, s)
    circle_ = lambda r, k: [tuple(p + d * k + r * (s * math.cos(a) + c * math.sin(a))) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    R = [circle_(r0, 0), circle_(r0, depth), circle_(r1, depth), circle_(r1, 0)]
    faces = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 4) * n + (j + 1) % n, ((i + 1) % 4) * n + j) for i in range(4) for j in range(n)]
    return m.add('tool', [at(*q) for r in R for q in r], faces, mat)


def knob(p, d, r, depth, mat=piano, rim=silver):
    p, d = V(*p), unit(d)
    return [rod(p, p + d * depth, r, mat, 32), ringed(r * .97, r * 1.06, p + d * depth * .75, d, depth * .3, rim, 32), rod(p + d * depth, p + d * (depth + .012), r * .1, white, 8)]


def pillow(sections, across, front, mat, n=36):
    """A cushion: (point on its middle line, half width, half thickness, bolster height) from end to end."""
    a, f, rings = unit(across), unit(front), []
    for p, w, h, side in sections:
        r = []
        for i in range(n):
            t = 2 * math.pi * i / n
            c, s = math.cos(t), math.sin(t)
            u, v = math.copysign(abs(c) ** .45, c), math.copysign(abs(s) ** .55, s)
            r.append(tuple(V(*p) + a * w * u + f * (h * v + (side * abs(u) ** 4 if s > 0 else 0))))
        rings.append(r)
    return loft('tool', rings, mat)


def web(path, w=.24, flat=.012, across=(1, 0, 0)):
    """Seatbelt webbing along a path."""
    out = []
    for p, q in zip(path, path[1:]):
        d = V(*q) - V(*p)
        out.append(brick(V(*p) - unit(d) * .01, d, np.cross(unit(d), unit(across)), w, flat * 2, np.linalg.norm(d) + .02, belt))
    return out


def vent(x, y, w, h, z, bars, upright=False):
    o = [cut(slab(rect(x - w, x + w, y - h, y + h, .08), z, .25, piano), box((x - w + .06, y - h + .06, z - .1), (x + w - .06, y + h - .06, z + .5), piano)),
         slab(rect(x - w + .05, x + w - .05, y - h + .05, y + h - .05), z + .2, .05, dark)]
    if upright:
        o += [box((q - .02, y - h + .05, z + .04), (q + .02, y + h - .05, z + .2), hard) for q in np.linspace(x - w + .14, x + w - .14, bars)]
    else:
        o += [box((x - w + .05, q - .02, z + .04), (x + w - .05, q + .02, z + .2), hard) for q in np.linspace(y - h + .14, y + h - .14, bars)]
    return o + [box((x - .06, y - .1, z - .02), (x + .06, y + .1, z + .1), silver)]


def frame_plate(outline, w, axis, lo, hi, mat):
    return cut(prism(outline, axis, lo, hi, mat), prism(inset(outline, w), axis, lo - .1, hi + .1, mat))


start('cabin')

# =====================================================================
# 1. INSTRUMENT PANEL, CENTER STACK, FULL-LENGTH FLOOR CONSOLE (`dash`)
# =====================================================================
LINE = [(-5.75, 13.55), (-7.4, 13.72), (-8.5, 13.55), (-8.95, 13.2), (-8.8, 12.6), (-8.45, 12.1), (-8.75, 11.7),
        (-8.85, 11.2), (-8.5, 10.4), (-8.15, 9.5), (-7.75, 9.2), (-7.1, 9.15), (-5.9, 9.9), (-5.5, 11.5)]


def pad_ring(x, d=0):
    back = max(0, abs(x) - 6.2) ** 2 * .1
    hood = max(0, 1 - (abs(x - 4.2) / 2.35) ** 4)
    r = []
    for z, y in inset(LINE, d) if d else LINE:
        k = 1 if z < -7 else 0
        top = max(0, min(1, (y - 12.9) / .5))
        r.append((x, y + hood * .38 * top * k, z + back * k - hood * .55 * top * k))
    return r


X = np.concatenate([np.linspace(-8.12, -6, 6), np.linspace(-5, 1.2, 8), np.linspace(1.75, 6.65, 15), np.linspace(7.0, 8.12, 4)])
pad = loft('tool', [pad_ring(x) for x in X], soft)
cut(pad, loft('tool', [pad_ring(x, .16) for x in np.concatenate([[-7.98], X[1:-1], [7.98]])], hard))
WHEEL, AXIS = V(4.2, 12.55, -11.35), unit((0, .47, -.88))

holes = [
    box((2.34, 11.95, -10.5), (6.06, 13.45, -7.2), hard),    # 12 in cluster opening
    box((-1.75, 9.0, -10), (1.75, 13.5, -7.4), hard),        # 14.4 in center stack opening
    box((-1.77, 13.1, -10), (1.77, 13.9, -7.72), hard),
    box((-2.04, 8.5, -10), (2.04, 10.76, -7.9), hard),
    box((-7.25, 9.25, -10), (-2.1, 12.45, -7.6), hard),      # glove boxes
    box((2.0, 9.0, -10), (6.6, 11.3, -7.4), hard),           # knee panel
    box((6.75, 11.35, -10), (7.55, 12.05, -7.7), hard),      # light switch
    box((1.71, 11.29, -10), (2.8, 11.99, -7.7), hard),       # rotary shifter
    box((-7.95, 8.9, -6.62), (7.95, 13.0, -5.2), hard),
    box((-1.9, 8.9, -7.3), (1.9, 10.8, -6.5), hard),
]
for h in holes:
    cut(pad, h)
for x in (-7.65, 7.65):
    cut(pad, box((x - .38, 12.25, -10), (x + .38, 13.15, -7.6), hard))
cut(pad, box((-6.4, 13.4, -6.15), (6.4, 14, -5.9), hard))
cut(pad, shell(cab, .02, .5, hard))

# Cluster bezel
hoop = round_off([(2.38, 12.0), (6.02, 12.0), (6.02, 13.42), (2.38, 13.42)], .5)
cluster_bezel = cut(slab(hoop, -8.95, .75, hard, .12), slab(inset(hoop, .17), -9.3, 1.6, hard, .12))

# Center stack bezel for 14.4 in portrait Uconnect 5
FACE = -9.28
lean = lambda y: FACE + (y - 10.4) * .15
mid = round_off([(-1.92, 10.35), (1.92, 10.35), (1.76, 11.4), (1.78, 13.62), (-1.78, 13.62), (-1.76, 11.4)], .2)
center_frame = slab(mid, FACE, 1.0, piano, .15, 10.35)
for x0, x1, y0, y1 in (
    (-1.14, 1.14, 10.52, 13.48),                             # 14.4 in portrait screen bay
    (1.22, 1.66, 11.65, 13.35),                              # driver center vent
    (-1.66, -1.22, 11.65, 13.35),                            # passenger center vent
):
    cut(center_frame, box((x0, y0, FACE - .5), (x1, y1, FACE + 2.0), piano))

# Rotary shifter + 4WD Auto buttons
S0 = V(2.27, 11.64, -8.78)
shifter_parts = [
    slab(rect(1.8, 2.72, 11.37, 11.91, .1), S0[2], .7, piano),
    knob((2.06, 11.62, S0[2]), E, .2, .24, hard),
    [slab(rect(x - .08, x + .08, y - .045, y + .045, .02), S0[2] - .02, .03, hard) for x in (2.4, 2.6) for y in (11.56, 11.68)],
    cut(slab(rect(1.75, 2.77, 11.32, 11.96, .12), S0[2] - .05, .16, silver), slab(rect(1.81, 2.71, 11.38, 11.9, .09), S0[2] - .3, .6, silver)),
]

# Light switch, knee panel, upper glove box (Limited leather + red accent trim)
light_sw = [slab(rect(6.8, 7.5, 11.4, 12.0, .1), -8.52, .5, hard), knob((7.12, 11.7, -8.52), E, .19, .16)]
knee = loft('tool', [
    [(2.05, 11.25, -8.98), (6.55, 11.25, -8.8), (6.55, 11.25, -8.62), (2.05, 11.25, -8.8)],
    [(2.05, 10.5, -9.05), (6.55, 10.5, -8.85), (6.55, 10.5, -8.67), (2.05, 10.5, -8.87)],
    [(2.15, 9.15, -8.3), (6.45, 9.15, -8.15), (6.45, 9.15, -7.97), (2.15, 9.15, -8.12)],
], hard)
cut(knee, rod(WHEEL - AXIS * 6, WHEEL, .62, hard, 36))
upper_gb = [
    loft('tool', [[(x, y, z) for y, z in ((12.4, -8.45), (12.0, -8.62), (11.45, -9.1), (11.3, -9.0), (11.3, -8.2), (12.4, -8.1))] for x in (-7.2, -2.15)], soft),
    slab(rect(-7.1, -2.25, 11.62, 11.74, .03), -9.03, .1, seat_insert, .45),  # Ebony Red accent strip
    slab(rect(-3.2, -2.5, 11.95, 12.2, .05), -8.7, .1, silver, .35),
]
defroster = [box((-6.38, 13.5, -6.14), (6.38, 13.6, -5.91), hard)]

# Full-length Limited floor console (between front bucket seats, z = -9.1 to -18.5)
console_body = loft('tool', [
    [(x, y, -9.2) for x, y in round_off([(-1.75, 7.2), (1.75, 7.2), (1.85, 10.35), (-1.85, 10.35)], .18)],
    [(x, y, -11.4) for x, y in round_off([(-1.68, 7.2), (1.68, 7.2), (1.72, 10.55), (-1.72, 10.55)], .18)],
    [(x, y, -18.4) for x, y in round_off([(-1.62, 7.2), (1.62, 7.2), (1.68, 10.65), (-1.68, 10.65)], .18)],
], soft)
# Cupholder recess + wireless charging pad + padded Black/Ebony Red armrest lid
cut(console_body, box((-1.25, 10.15, -13.9), (1.25, 10.9, -11.5), piano))
console_trim = [
    box((-1.35, 10.55, -11.45), (1.35, 10.68, -9.55), piano),                # sliding console tray / phone charger
    [cut(rod((s * .55, 10.1, -12.7), (s * .55, 10.62, -12.7), .44, piano, 28),
         rod((s * .55, 10.18, -12.7), (s * .55, 10.8, -12.7), .38, piano, 28)) for s in (1, -1)],
    pillow([((0, 10.82, z), 1.58, h, 0) for z, h in ((-14.1, .1), (-14.3, .22), (-16.2, .26), (-18.1, .22), (-18.35, .1))], (1, 0, 0), (0, 1, 0), soft),
    box((-1.15, 11.02, -18.0), (1.15, 11.1, -14.4), seat_insert),            # Ebony Red center console lid inlay
    box((-1.45, 7.4, -18.52), (1.45, 10.3, -18.38), hard),                   # rear console vents / USB panel
    [box((s * .65 - .3, 9.5, -18.58), (s * .65 + .3, 10.1, -18.45), piano) for s in (1, -1)],
]

# Pedals (brake & accelerator)
pedals = [
    beam([(3.68, 11.2, -5.5), (3.7, 10.2, -5.75), (3.78, 9.2, -6.2), (3.85, 8.55, -6.55)], .16, .3, frame_black),
    slab(rect(3.4, 4.35, 8.2, 8.75, .1), -6.78, .1, rubber, .35),
    beam([(2.95, 9.6, -5.15), (2.95, 9.0, -5.6), (2.95, 8.3, -6.0)], .12, .14, black),
    slab(rect(2.72, 3.18, 7.55, 8.65, .08), -6.35, .08, rubber, .3),
]

alone('dash', pad, cluster_bezel, center_frame, shifter_parts, light_sw, knee, upper_gb, defroster, console_body, console_trim, pedals)

# =====================================================================
# 2. 14.4 IN PORTRAIT UCONNECT 5 TOUCHSCREEN (`uconnect_screen`)
# =====================================================================
uconnect = [
    slab(rect(-1.12, 1.12, 10.55, 13.45, .08), lean(10.55) - .02, .42, piano, .15),          # outer glass bezel
    slab(rect(-1.02, 1.02, 10.72, 13.34, .05), lean(10.72) - .032, .02, screen, .15),        # 14.4 in portrait display
    # Subtle portrait Uconnect 5 UI regions (status bar, nav upper card, media/climate lower cards)
    slab(rect(-.94, .94, 13.14, 13.28, .02), lean(13.14) - .038, .01, hard, .15),
    slab(rect(-.94, .94, 11.95, 13.06, .04), lean(11.95) - .038, .01, hard, .15),
    slab(rect(-.94, -.04, 11.12, 11.86, .04), lean(11.12) - .038, .01, hard, .15),
    slab(rect(.04, .94, 11.12, 11.86, .04), lean(11.12) - .038, .01, hard, .15),
    [slab(rect(-.90 + .31 * i, -.64 + .31 * i, 10.78, 11.02, .03), lean(10.78) - .038, .01, (blue if i == 2 else hard), .15) for i in range(6)],
    # Volume & Tune knobs + flanking climate toggles along the lower edges
    [knob((s * .88, 10.63, lean(10.63) - .03), E, .11, .12) for s in (1, -1)],
    [slab(rect(x - .11, x + .11, 10.58, 10.69, .02), lean(10.58) - .04, .03, silver, .15) for x in (-.48, -.16, .16, .48)],
    box((-.98, 10.8, lean(12.0) + .38), (.98, 13.2, lean(12.0) + 1.25), cast),               # rear head-unit chassis
]
alone('uconnect_screen', uconnect)

# =====================================================================
# 3. 12 IN TFT DIGITAL INSTRUMENT CLUSTER (`cluster_screen`)
# =====================================================================
C = V(4.2, 12.72, -8.15)
cluster = [
    slab(rect(C[0] - 1.66, C[0] + 1.66, 12.04, 13.38, .28), C[2], .35, piano),
    slab(rect(C[0] - 1.54, C[0] + 1.54, 12.14, 13.28, .22), C[2] - .015, .02, screen),       # 12 in widescreen TFT
    # Digital tach/speedo rings + center info readout (oil level / off-road status)
    [ringed(.44, .50, C + V(s * 1.0, 0, -.02), E, .012, blue, 32) for s in (1, -1)],
    [ringed(.36, .41, C + V(s * 1.0, 0, -.022), E, .01, white, 32) for s in (1, -1)],
    slab(rect(C[0] - .42, C[0] + .42, 12.32, 13.12, .05), C[2] - .022, .01, hard),
    slab(rect(C[0] - .26, C[0] + .26, 12.64, 12.88, .03), C[2] - .026, .01, blue),
]
alone('cluster_screen', cluster)

# =====================================================================
# 4. STEERING WHEEL & COLUMN (`steering_wheel`)
# =====================================================================
up = unit(np.cross((1, 0, 0), AXIS))
up = up if up[1] > 0 else -up
ON = lambda a, b, d=0: WHEEL + V(1, 0, 0) * a + up * b + AXIS * d
rim = m.add(
    'tool',
    [at(*ON((1.76 + .14 * math.cos(q)) * math.cos(t), (1.76 + .14 * math.cos(q)) * math.sin(t), .17 * math.sin(q)))
     for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)
     for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)],
    [(i * 14 + j, i * 14 + (j + 1) % 14, ((i + 1) % 64) * 14 + (j + 1) % 14, ((i + 1) % 64) * 14 + j)
     for i in range(64) for j in range(14)],
    soft,
)
flat = lambda pts, d0, d1, mat: loft('tool', [[tuple(ON(a, b, d)) for a, b in pts] for d in (d0, d1)], mat)
hub = flat(round_off([(-.85, .5), (.85, .5), (.8, -.4), (.45, -.75), (-.45, -.75), (-.8, -.4)], .2), -.35, -.08, hard)
arms = (
    [flat(round_off([(s * .75, .42), (s * 1.68, .3), (s * 1.72, -.12), (s * .75, -.28)], .06), -.22, -.02, hard) for s in (1, -1)]
    + [flat(round_off([(s * .28, -.6), (s * .5, -.6), (s * .72, -1.62), (s * .42, -1.7)], .05), -.2, -.04, silver) for s in (1, -1)]
)
airbag_pad = [
    flat(round_off([(-.78, .46), (.78, .46), (.74, -.36), (.42, -.68), (-.42, -.68), (-.74, -.36)], .2), -.06, .12, soft),
    flat(round_off([(-.62, .34), (.62, .34), (.58, -.28), (.34, -.54), (-.34, -.54), (-.58, -.28)], .2), .11, .17, soft),
]
sw_switches = [
    flat(rect(*sorted((s * .92, s * 1.45)), -.12, .3, .06), -.03, .05, piano)
    for s in (1, -1)
]
column = ON(0, 0, -.62)
foot = column - AXIS * 4.05
sh = column - AXIS * .1
shroud = loft('tool', [[tuple(sh - AXIS * d + V(1, 0, 0) * a + up * b) for a, b in round_off([(-w, -h), (w, -h), (w, h * .8), (-w, h * .8)], .2)] for d, w, h in ((0, .62, .58), (.9, .66, .62), (1.7, .6, .55))], hard)
alone('steering_wheel', rim, hub, arms, airbag_pad, sw_switches, rod(ON(0, 0, -.6), ON(0, 0, -.3), .3, steel, 24),
      rod(column - AXIS * .75, foot + AXIS * .6, .28, cast, 24), shroud)

# =====================================================================
# 5. GLOVE BOX, TENSION TETHER, HVAC INLET, CABIN AIR FILTER & COVER
# =====================================================================
gb_door = loft('tool', [[(x, y, z) for y, z in ((11.2, -9.0), (10.4, -8.88), (9.35, -8.4), (9.35, -8.25), (10.4, -8.7), (11.2, -8.8))] for x in (-7.2, -2.15)], soft)
gb_bin = cut(box((-7.1, 9.45, -8.6), (-2.25, 11.1, -7.35), hard), box((-7.0, 9.55, -8.55), (-2.35, 11.3, -7.45), hard))
gb_latch = [slab(rect(-3.5, -2.55, 10.75, 11.0, .06), -8.98, .08, piano, .1), rod((-3.35, 10.87, -8.95), (-3.35, 10.87, -9.02), .07, silver, 16)]
alone('glove_box', gb_door, gb_bin, gb_latch)

# Glove box tension tether (outboard right side of glove box bin to dash structure)
alone('glove_box_tether',
      tube('tool', [(-7.22, 10.65, -8.45), (-7.28, 10.75, -8.05), (-7.24, 10.85, -7.55)], .045, black, sides=10),
      rod((-7.32, 10.65, -8.45), (-7.14, 10.65, -8.45), .09, hard, 14),
      rod((-7.34, 10.85, -7.55), (-7.16, 10.85, -7.55), .09, hard, 14))

# HVAC air inlet housing behind glove box (adapted from 2023/door_and_air.py)
FRONT, REAR = -4.74, -6.36
hvac_inlet = prism([(FRONT, 10.5), (REAR + .02, 10.5), (REAR + .02, 12.45), (-5.6, 12.7), (FRONT, 12.25)], 'x', -7.35, -5.78, hvac_case_mat)
cut(hvac_inlet, prism([(FRONT - .06, 10.4), (REAR + .08, 10.4), (REAR + .08, 12.4), (-5.6, 12.8), (-5.3, 12.85), (FRONT - .06, 12.35)], 'x', -7.29, -5.84, hvac_case_mat))
cut(hvac_inlet, box((-7.25, 10.62, REAR - .1), (-5.88, 11.0, REAR + .2), hvac_case_mat))
bx, bz = -6.55, -5.62
blower_scroll = prism(circle(bx, bz, .85, 28), 'y', 9.45, 10.52, hvac_case_mat)
alone('hvac_housing', hvac_inlet, blower_scroll, box((-5.78, 9.5, -6.2), (-2.0, 12.0, -4.85), hvac_case_mat))

# Cabin air filter cover (clip-on door on rear face of HVAC inlet)
filter_cover = [
    prism(rect(-7.3, -5.83, 10.57, 11.05, .06), 'z', REAR - .06, REAR - .005, hard),
    prism(rect(-7.2, -5.93, 10.67, 10.95, .05), 'z', REAR - .085, REAR - .055, hard),
    [box((x - .05, 10.68, REAR - .13), (x + .05, 10.94, REAR - .01), hard) for x in (-7.33, -5.79)],
    [box((x - .06, 10.74, REAR - .16), (x + .06, 10.88, REAR - .12), plug_grey) for x in (-7.33, -5.79)],
    [box((-6.8, y, REAR - .1), (-6.35, y + .025, REAR - .08), hard) for y in (10.74, 10.81, 10.88)],
]
alone('cabin_filter_cover', filter_cover)

# N95+Bio pleated cabin air filter (with downward airflow arrow)
fy = 10.8
zs = np.linspace(-4.9, REAR + .18, 22)
filter_pleats = prism(
    [(z, fy + (.1 if i % 2 else -.05)) for i, z in enumerate(zs)]
    + [(z, fy + (.05 if i % 2 else -.1)) for i, z in reversed(list(enumerate(zs)))],
    'x', -7.2, -5.94, filter_paper,
)
filter_arrow = prism(
    [(-6.66, fy - .02), (-6.48, fy - .02), (-6.48, fy - .06), (-6.4, fy - .06), (-6.57, fy - .11), (-6.74, fy - .06), (-6.66, fy - .06)],
    'z', REAR + .105, REAR + .125, white,
)
alone('cabin_filter',
      frame_plate([(-7.24, -4.84), (-5.9, -4.84), (-5.9, REAR + .12), (-7.24, REAR + .12)], .06, 'y', fy - .12, fy + .12, hard),
      filter_pleats, filter_arrow)

# =====================================================================
# 6. FRONT QUILTED LEATHER BUCKET SEATS (`seat_front`), JACK COVER & FUNNEL
# =====================================================================
R = lambda y0, z0, t, L: V(0, y0 + L * math.cos(t), z0 - L * math.sin(t))
LEAN = math.radians(20)
seat_x = 4.2


def chair(x, w, z0, z1, y0, h, side, insert_w):
    P = [((x, y0 - .55, z0 + .02), w * .86, .2, 0),
         ((x, y0 - .25, z0 + .12), w * .95, h * .75, side * .3),
         ((x, y0 + .05, z0 - .4), w, h, side * .6),
         ((x, y0 - .02, (z0 + z1) / 2), w, h, side),
         ((x, y0 - .15, z1 + .6), w, h, side),
         ((x, y0 - .15, z1), w * .94, h * .7, side * .5)]
    Q = [((x, q[0][1] + .06, q[0][2] - (.02 if i else -.02)), insert_w, q[2], 0) for i, q in enumerate(P[2:5])]
    return [pillow(P, (1, 0, 0), (0, 1, 0), seat_base), pillow(Q, (1, 0, 0), (0, 1, 0), seat_insert)]


def back(x, w, base, L, h, side, insert_w, lean=LEAN, top=.8):
    y0, z0 = base
    n = (0, math.sin(lean), math.cos(lean))
    S = [(-.05, .9, .7, .4), (.4, 1, 1, .8), (L * .45, 1, 1.05, 1), (L * .78, .96, .9, .6), (L * .94, top, .7, .1), (L, top * .85, .45, 0)]
    P = [(R(y0, z0, lean, L_) + V(x, 0, 0), w * a, h * b, side * c) for L_, a, b, c in S]
    Q = [(P[i][0] + V(*n) * .05, insert_w * k, P[i][2], 0) for i, k in ((1, 1), (2, 1), (3, .92))]
    return [pillow(P, (1, 0, 0), n, seat_base), pillow(Q, (1, 0, 0), n, seat_insert)]


def headrest(x, base, L, w, lean=LEAN, up_=.95):
    y0, z0 = base
    n = (0, math.sin(lean), math.cos(lean))
    pts = [(L + .22, .8, .28), (L + .38, 1, .42), (L + .38 + up_ * .5, 1, .46), (L + .38 + up_ * .85, .95, .36), (L + .38 + up_, .75, .2)]
    return [
        pillow([(R(y0, z0, lean, a) + V(x, 0, 0) + V(*n) * .06, w * b, c, 0) for a, b, c in pts], (1, 0, 0), n, seat_base),
        [rod(R(y0, z0, lean, L - .25) + V(x + s * w * .5, 0, 0), R(y0, z0, lean, L + .5) + V(x + s * w * .5, 0, 0), .06, chrome, 12) for s in (1, -1)],
    ]


Z0, Z1, Y = -12.6, -17.6, 9.2
HINGE = (9.35, -17.0)
front_seats = []
for s in (1, -1):
    cx = s * seat_x
    front_seats += chair(cx, 2.45, Z0, Z1, Y, .55, .32, 1.45)
    front_seats += back(cx, 2.4, HINGE, 6.0, .52, .40, 1.38)
    front_seats += headrest(cx, HINGE, 6.0, 1.25)
    # Seat tracks and base frame
    for rx in (cx - 1.75, cx + 1.75):
        front_seats += [
            box((rx - .16, 7.05, -18.0), (rx + .16, 7.2, -12.9), steel),
            box((rx - .1, 7.2, -17.8), (rx + .1, 7.4, -13.2), frame_black),
            box((rx - .06, 7.38, -17.4), (rx + .06, 8.75, -13.3), frame_black),
        ]
    # Outboard side shield
    sx0, sx1 = sorted((s * 6.68, s * 6.95))
    front_seats.append(loft('tool', [[(x, y, z) for z, y in round_off([(-12.9, 8.25), (-12.95, 8.85), (-14.5, 9.0), (-16.3, 9.15), (-17.2, 10.1), (-18.0, 9.9), (-18.1, 8.6), (-17.3, 8.1)], .25)] for x in (sx0, sx1)], hard))
    # Inboard seatbelt buckle
    front_seats += [
        brick((s * 1.72, 8.55, -16.9), (-s * .1, 1, .1), (0, 0, 1), .22, .1, .55, belt),
        brick((s * 1.68, 9.05, -16.85), (-s * .1, 1, .1), (0, 0, 1), .3, .16, .5, hard),
        brick((s * 1.63, 9.53, -16.8), (-s * .1, 1, .1), (0, 0, 1), .22, .1, .06, red),
    ]
alone('seat_front', front_seats)

# Under-passenger-seat jack & tools access cover + emergency capless refueling funnel
alone('jack_access_cover',
      prism(round_off([(-16.8, 6.75), (-13.2, 6.75), (-13.2, 7.85), (-16.8, 7.85)], .12), 'x', -6.8, -6.38, hard),
      box((-6.84, 7.2, -15.3), (-6.78, 7.42, -14.7), piano))

alone('emergency_funnel',
      tube('tool', [(-4.8, 7.05, -14.8), (-4.8, 7.05, -13.6), (-4.8, 7.05, -13.0)], [.34, .14, .10], plug_grey, sides=18, bend=False))

# =====================================================================
# 7. REAR 60/40 FOLDING SPLIT RECLINE SEATS (`seat_rear`)
# =====================================================================
RH = (9.55, -25.85)
LEAN2 = math.radians(12)
rear_seats = []
for x0, x1 in ((-1.45, 7.3), (-7.3, -1.55)):
    x, w = (x0 + x1) / 2, (x1 - x0) / 2
    rear_seats += chair(x, w, -20.7, -26.0, 9.35, .52, .08, w * .8)
    rear_seats += back(x, w, RH, 5.5, .42, .06, w * .8, LEAN2, .96)
    legs = [x0 + .5, x1 - .5]
    rear_seats.append(box((x0 + .3, 8.45, -25.90), (x1 - .3, 8.6, -21.20), frame_black))
    for q in legs:
        rear_seats += [
            box((q - .1, FLOOR + .35, -25.80), (q + .1, 8.5, -25.40), steel),
            box((q - .2, FLOOR + .22, -26.05), (q + .2, FLOOR + .36, -25.20), steel),
            beam([(q, FLOOR + .5, -25.50), (q, 8.45, -22.30)], .1, .2, steel, 'x'),
        ]
for hx in (4.9, 0.0, -4.9):
    rear_seats += headrest(hx, RH, 5.5, 1.15, LEAN2, .8)
for bx in (1.9, -1.0, -2.1):
    rear_seats += [
        brick((bx, 9.55, -25.3), (0, 1, .5), (1, 0, 0), .1, .24, .3, belt),
        brick((bx, 9.8, -25.15), (0, 1, .5), (1, 0, 0), .16, .3, .4, hard),
        brick((bx, 10.15, -24.97), (0, 1, .5), (1, 0, 0), .1, .22, .06, red),
    ]
alone('seat_rear', rear_seats)

# =====================================================================
# 8. CREW CAB INTERIOR SHELL & TRIM (visual context)
# =====================================================================
# Carpet over floor and transmission tunnel
def ground(t0, t1, mat):
    o = box((-8.6 - t1 * .3, FLOOR + t0, -28.6), (8.6 + t1 * .3, FLOOR + t1, -4.75), mat)
    for z0, y, x in ((-11.4, 8.55, 2.5), (-20.1, 8.2, 2.2)):
        o = fuse(o, box((-x - t1, FLOOR + t0, z0 - t1), (x + t1, y + t1, -4.75), mat))
        cut(o, box((-x - t0, FLOOR - 1, z0 - t0), (x + t0, y + t0, -4), mat))
    return o


rug = ground(.03, .18, carpet)
front_wall = box((-8.5, 6.6, -4.7), (8.5, 10.6, -4.585), carpet)
cut(front_wall, rod((4.4, 9.0, -6), (4.4, 9.0, -4), .55, carpet))
cut(front_wall, box((-2.35, 6, -5), (2.35, 8.55, -4), carpet))
cut(front_wall, box((-5.9, 9.4, -5), (1.9, 11, -4), carpet))
alone('carpet', rug, front_wall, slab(rect(5.0, 6.9, 7.0, 8.4, .15), -5.6, .25, carpet, .5))

# Outer vents, center vents, dash end covers, kick panels (twin L/R)
put('dash_vent_outer', vent(7.65, 12.7, .36, .43, -8.42, 6))
put('center_vent', vent(1.44, 12.5, .21, .82, lean(12.5) + .02, 10))
put('dash_end_cover', prism(inset([(z, y) for _, y, z in pad_ring(8.12)], .12), 'x', 8.13, 8.21, hard))
put('kick_panel', prism(round_off([(-6.55, 6.75), (-4.72, 6.75), (-4.72, 10.7), (-5.9, 10.7), (-6.3, 9.0)], .15), 'x', 8.4, 8.5, trim_dark))

# Door trim panels (Black leather upper/armrest + Ebony Red inlay)
SIDE = 8.76


def door_panel(outline, front):
    top = 13.57
    a = [p for p in inset(outline, .42)]
    pts = []
    for p, q in zip(a, a[1:] + a[:1]):
        if p[1] <= top:
            pts.append(p)
        if (p[1] <= top) != (q[1] <= top):
            t = (top - p[1]) / (q[1] - p[1])
            pts.append((p[0] + (q[0] - p[0]) * t, top))
    pts = [(z, max(y, 6.76)) for z, y in pts]
    pts = [p for i, p in enumerate(pts) if np.linalg.norm(np.subtract(p, pts[i - 1])) > .02]
    zs = [p[0] for p in pts]
    f, r = (-8.75 if front else max(zs)), min(zs)
    P = lambda t: f + (r - f) * t
    low_, D = 6.76, lambda pts_, x0, x1, mat: prism(pts_, 'x', x0, x1, mat)
    panel = D(round_off(pts, .15), SIDE - .16, SIDE, hard)
    cut(panel, D([(-5, 13.0), (-7.7, 13.8), (-5, 14.5)] if front else [(-26.1, 13.8), (-28, 12.9), (-28, 14.5)], 5, 12, hard))
    roll = [D(round_off([(P(.03), 13.1), (P(.03), 13.7), (P(.94), 13.7), (P(.94), 13.1)], .15), SIDE - .42, SIDE - .1, soft)]
    inlay = [D(round_off([(P(.42), 12.15), (P(.42), 12.95), (P(.95), 12.95), (P(.95), 12.15)], .1), SIDE - .26, SIDE - .1, seat_insert)]
    rest = [D(round_off([(P(.1), 11.05), (P(.14), 11.65), (P(.5), 11.72), (P(.93), 11.72), (P(.93), 11.25), (P(.5), 11.1)], .15), SIDE - .72, SIDE - .1, soft)]
    pocket_ = cut(
        D(round_off([(P(.34), low_ + .35), (P(.3), 8.6), (P(.92), 8.6), (P(.94), low_ + .8)], .2), SIDE - .5, SIDE - .1, hard),
        D(round_off([(P(.37), low_ + .55), (P(.33), 8.9), (P(.89), 8.9), (P(.9), low_ + 1.0)], .15), SIDE - .42, SIDE - .2, hard),
    )
    pull = cut(
        D(round_off([(P(.13), 12.0), (P(.16), 12.95), (P(.38), 12.95), (P(.4), 12.0)], .15), SIDE - .3, SIDE - .1, piano),
        D(round_off([(P(.16), 12.12), (P(.19), 12.83), (P(.35), 12.83), (P(.37), 12.12)], .1), SIDE - .6, SIDE - .2, piano),
    )
    handle = D(round_off([(P(.18), 12.3), (P(.19), 12.55), (P(.34), 12.6), (P(.34), 12.35)], .08), SIDE - .42, SIDE - .3, silver)
    name = 'front' if front else 'rear'
    put(f'door_trim_{name}', panel, roll, inlay, rest, pocket_, pull, handle)


door_panel(DOOR_F, True)
door_panel(DOOR_R, False)

# Headliner, overhead console, sun visors, rearview mirror, pillars, grab handles, rear cab panel
lining = shell(cab, -.42, .1, headliner_mat)
cut(lining, box((-12, 10, -40), (12, 18.12, 10), headliner_mat))
alone('headliner', lining)
alone('overhead_console',
      loft('tool', [[(x, y, z) for x, z in rect(-w, w, -15.5 + k, -12.95 - k, .3)] for y, w, k in ((18.48, .95, 0), (18.2, .9, .05), (18.05, .78, .18))], headliner_mat),
      [box((x, 18.02, -13.75), (x + .32, 18.07, -13.35), white) for x in (-.72, .4)],
      box((-.55, 18.02, -15.2), (.55, 18.07, -14.4), hard))
put('sun_visor',
    loft('tool', [[(x, y, z) for x, z in ((1.1, -12.75), (5.9, -13.05), (5.9, -14.55), (5.6, -14.75), (1.3, -14.5), (1.1, -14.3))] for y in (17.78, 17.9)], headliner_mat),
    rod((5.95, 17.84, -12.95), (1.0, 17.84, -12.72), .05, headliner_mat, 10))
alone('rearview_mirror',
      rod((0, 17.75, -11.5), (0, 17.15, -12.0), .07, hard, 12),
      pillow([((0, y, -12.1 - (y - 17.0) * .15), w, .12, 0) for y, w in ((16.75, 1.1), (16.85, 1.25), (17.1, 1.28), (17.3, 1.22), (17.38, 1.05))], (1, 0, 0), E, hard, 24),
      slab(rect(-1.15, 1.15, 16.83, 17.3, .12), -12.26, .02, chrome, -.15))

strip = lambda pts, mat: sheet(cab, pts, 'x', 5, 12, mat, -.42, .1)
put('a_pillar_trim', strip([(-5.5, 13.96), (-6.55, 13.96), (-10.0, 17.0), (-11.9, 18.1), (-11.2, 18.1), (-9.2, 17.0)], headliner_mat))
put('b_pillar_trim', strip([(-16.35, 13.96), (-17.95, 13.96), (-17.95, 18.1), (-16.35, 18.1)], headliner_mat),
    prism(round_off([(-16.35, 13.72), (-17.95, 13.72), (-17.95, 7.0), (-16.35, 7.0)], .1), 'x', 8.42, 8.5, hard))
put('c_pillar_trim', strip([(-26.2, 13.96), (-28.2, 13.96), (-27.9, 17.0), (-27.2, 18.1), (-25.6, 18.1), (-26.0, 17.3)], headliner_mat),
    prism(round_off([(-27.55, 13.72), (-28.55, 13.72), (-28.55, 7.0), (-27.5, 7.0)], .1), 'x', 8.62, 8.72, hard))
put('grab_handle', tube('tool', [(7.62, 14.6, -8.25), (7.35, 14.85, -8.6), (7.25, 15.7, -9.6), (7.4, 16.3, -10.5)], .11, headliner_mat, sides=12))
alone('cab_back_panel', slab(round_off([(-8.3, 7.0), (8.3, 7.0), (8.3, 12.6), (7.4, 14.2), (-7.4, 14.2), (-8.3, 12.6)], .3), -28.66, .06, hard))

os.makedirs(OUT, exist_ok=True)
finish(os.path.join(OUT, 'cabin.glb'), groups['cabin'])
