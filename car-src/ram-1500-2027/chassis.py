"""Builds front_corner.glb, rear_corner.glb and steering.glb for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4:
Adapted DT suspension, brakes, steering, Electric Park Brake actuators, and 4-Corner Active-Level Air Suspension
(Off-Road Group Extra-Heavy-Duty dampers, front air struts, rear air springs, closed-loop compressor & reservoir).
Run from the repo's folder: python3 car-src/ram-1500-2027/chassis.py OUT_FOLDER"""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
AXLE = -BASE                                                 # -38.99 (153.5 in Crew Cab 6'4" wheelbase)


def brakes(end, hub, z, radius, thick, height, mid, half, pistons, hose_at):
    y, xi = TIRE, hub - height
    xo, plate = xi + thick, thick * .33
    a, b = mid - half, mid + half
    vanes = [sweep([(1.12, xi + plate - .01), (radius - .01, xi + plate - .01), (radius - .01, xo - plate + .01), (1.12, xo - plate + .01)], y, z, i * 9, i * 9 + 2.6, steel, 2) for i in range(40)]
    put(f'{end}_rotor',
        lathe([(.42, hub), (1.0, hub), (1.05, hub - .05), (1.05, xo), (radius, xo), (radius, xo - plate), (.95, xo - plate), (.95, hub - .09), (.42, hub - .09)], y, z, steel, 96),
        lathe([(1.08, xi), (radius, xi), (radius, xi + plate), (1.08, xi + plate)], y, z, steel, 96), vanes)
    for s in (1, -1):
        cut(bpy.data.objects[f'{end}_rotor' + ('' if s > 0 else '_r')], rod(V(s, 1, 1) * V(*around(y, z, .7, 0, hub - .056)), V(s, 1, 1) * V(*around(y, z, .7, 0, hub + .05)), .085, steel, 24))
    put(f'{end}_rotor_bolt', bolt(around(y, z, .7, 0, hub - .056), (1, 0, 0), .05, .2))
    put(f'{end}_pad_inner', sweep([(1.3, xi - .1), (radius - .03, xi - .1), (radius - .03, xi - .01), (1.3, xi - .01)], y, z, a + 13, b - 13, dark), sweep([(1.27, xi - .16), (radius, xi - .16), (radius, xi - .1), (1.27, xi - .1)], y, z, a + 12, b - 12, frame_black),
        [sweep([(1.62, xi - .18), (1.84, xi - .18), (1.84, xi - .1), (1.62, xi - .1)], y, z, q, q + 4.5, frame_black, 3) for q in (a + 8, b - 12.5)])
    put(f'{end}_pad_outer', sweep([(1.3, xo + .01), (radius - .03, xo + .01), (radius - .03, xo + .1), (1.3, xo + .1)], y, z, a + 13, b - 13, dark), sweep([(1.27, xo + .1), (radius, xo + .1), (radius, xo + .16), (1.27, xo + .16)], y, z, a + 12, b - 12, frame_black),
        [sweep([(1.62, xo + .1), (1.84, xo + .1), (1.84, xo + .2), (1.62, xo + .2)], y, z, q, q + 4.5, frame_black, 3) for q in (a + 8, b - 12.5)])
    x0 = xi - .42
    bridge = [(1.15, x0), (2.32, x0), (2.32, xo + .33), (1.6, xo + .33), (1.6, xo + .18), (radius + .06, xo + .18), (radius + .06, x0 + .26), (1.15, x0 + .26)]
    put(f'{end}_adapter', sweep([(1.1, x0 + .01), (1.5, x0 + .01), (1.5, x0 + .24), (1.1, x0 + .24)], y, z, a + 2, b - 2, cast), [sweep(bridge, y, z, q, q + 10, cast, 4) for q in (a, b - 10)])
    put(f'{end}_adapter_bolts', [bolt(around(y, z, 1.32, q, x0 - .3), (-1, 0, 0), .11, .5) for q in (a + 5, b - 5)])
    c0 = x0 - .38
    fingers = [sweep([(1.38, xo + .17), (2.0, xo + .17), (2.0, xo + .32), (1.38, xo + .32)], y, z, q0, q1, cast, 5) for q0, q1 in ((a + 13, mid - 6), (mid - 3, mid + 3), (mid + 6, b - 13))]
    lugs = [sweep([(1.95, x0 - .2), (2.27, x0 - .2), (2.27, x0 - .03), (1.95, x0 - .03)], y, z, q0, q1, cast, 5) for q0, q1 in ((a, a + 14), (b - 14, b))]
    bores = [rod(around(y, z, 1.72, q, c0 - .12), around(y, z, 1.72, q, xi - .17), .33, cast, 28) for q in ([mid - 11, mid + 11] if pistons == 2 else [mid])]
    put(f'{end}_caliper', sweep([(1.53, c0), (2.2, c0), (2.3, c0 + .15), (2.3, xo + .28), (2.2, xo + .33), (1.98, xo + .33), (1.98, xi - .18), (1.53, xi - .18)], y, z, a + 12.5, b - 12.5, cast), fingers, lugs, bores)
    put(f'{end}_caliper_bolts', [bolt(around(y, z, 2.12, q, x0 - .2), (-1, 0, 0), .085, .4) for q in (a + 5, b - 5)])
    banjo, out = V(*around(y, z, 2.28, hose_at, c0 + .17)), V(*around(0, 0, 1, hose_at, 0))
    put(f'{end}_banjo_bolt', bolt(banjo + out * .1, out, .07, .3))
    return (banjo, out), x0


def hose(name, begin, path, bracket):
    p, out = begin
    put(name, rod(p, p + out * .1, .12, steel), tube('tool', [p + out * .05, *path], .06, rubber, sides=10), rod(path[-1], V(*path[-1]) - V(.2, 0, 0), .09, steel), bracket)


def shield(name, x, z, a0, a1, r0, r1):
    put(name, sweep([(r0, x), (r1, x), (r1 + .02, x + .1), (r1, x + .1), (r1 - .02, x + .03), (r0, x + .03)], TIRE, z, a0, a1, steel, 40))


def studs(hub, z):
    return [rod(around(TIRE, z, .6985, 90 + 60 * i, hub - .12), around(TIRE, z, .6985, 90 + 60 * i, hub + .42), .07, steel, 12) for i in range(6)]


LOWER = [V(3.7, 2.75, 2.2), V(3.7, 2.75, -2.15)]
UPPER = [V(5.15, 7.15, 1.25), V(5.15, 7.15, -1.25)]
BALL_LOW, BALL_UP = V(7.85, 2.78, 0), V(6.82, 7.14, -.1)
SHOCK, TOP = V(6.7, 2.85, .55), V(5.8, 7.77, .35)
TIE = V(7.55, 4.3, 1.55)
BAR = V(4.3, 3.95, -3.1)
LINK = V(5.85, 4.2, -.95)
HOSE_F = V(4.95, 6.2, -1.95)
RACK = V(3.3, 4.3, 2.2)
RACK_BOLT = V(2.7, 2.75, 2.2)

LCA = [V(4.92, 3.7, AXLE + 6.3), V(4.92, 3.45, AXLE + .85)]
UCA = [V(4.6, 4.75, AXLE + 4.5), V(4.6, 4.95, AXLE + .5)]
SPRING = V(5.75, 4.6, AXLE - .1)
SPRING_TOP = 7.0
DAMPER = [V(6.15, 3.35, AXLE + .95), V(6.1, 7.2, AXLE + 2.1)]
TRACKBAR = [V(4.9, 5.1, AXLE - 1.35), V(-4.7, 5.25, AXLE - 1.35)]
REAR_BAR = V(4.7, 3.7, AXLE - .9)
REAR_LINK = [V(5.72, 4.0, AXLE - 2.5), V(6.05, 6.35, AXLE - 2.5)]
HOSE_R = V(5.1, 6.5, AXLE - 1.6)
COVER_R = 1.16

# ---- front corner (SLA + 4-Corner Active-Level Air Strut + Off-Road Extra-HD damper)
start('front_corner')
hub, y0 = HUB[0], TIRE
EDGE = [(3.7, 2.47), (4.2, 2.44), (4.9, 2.12), (5.9, 1.5), (6.6, 1.3), (7.15, 1.12), (7.52, .6), (7.85, .3), (7.85, -.3), (7.5, -.44), (7.0, -.74), (6.0, -1.24), (4.9, -2.06), (4.2, -2.39), (3.7, -2.42),
        (3.7, -1.88), (4.15, -1.86), (4.7, -1.52), (5.55, -.74), (5.9, -.3), (5.95, .25), (5.6, .82), (4.7, 1.56), (4.15, 1.91), (3.7, 1.93)]
edge = round_off(EDGE, .12, 4)
arm = prism(edge, 'y', 2.5, 2.98, cast)
pocket = inset(edge, .085)
cut(arm, prism(pocket, 'y', 2.79, 3.2, cast))
cut(arm, prism(pocket, 'y', 2.3, 2.7, cast))
arm = [arm, rod((LINK[0], 2.56, LINK[2]), (LINK[0], 2.95, LINK[2]), .25, cast, 28), box((6.34, 2.56, .04), (7.06, 2.92, 1.04), cast)]
arm += [prism([(x0 - .035, z0), (x0 + .035, z0), (x1 + .035, z1), (x1 - .035, z1)], 'y', 2.56, 2.75, cast) for x0, z0, x1, z1 in ((6.15, -1.1, 6.15, 1.3), (5.3, -1.78, 5.0, -1.26), (5.3, 1.84, 5.0, 1.3), (4.5, -2.24, 4.4, -1.72), (4.5, 2.3, 4.4, 1.76))]
for o in arm[3:]:
    cut(o, prism(inset(edge, .04), 'y', 2, 4, cast), 'INTERSECT')
for o in arm:
    cut(o, box((6.42, 2, .14), (6.98, 4, .96), cast))
    cut(o, rod((LINK[0], 2, LINK[2]), (LINK[0], 4, LINK[2]), .07, cast))
arm += [tube('tool', [(BALL_LOW[0], y, BALL_LOW[2]) for y in (2.5, 2.53, 2.94, 3.0, 3.06)], [.3, .33, .33, .28, .2], cast, sides=32, bend=False), rod(BALL_LOW, BALL_LOW - V(0, .51, 0), .07, steel), tube('tool', [(BALL_LOW[0], y, BALL_LOW[2]) for y in (2.44, 2.47, 2.5, 2.52)], [.17, .25, .27, .2], rubber, sides=24, bend=False)]
arm += [tube('tool', [p + V(0, 0, 0), p + V(.3, 0, 0), p + V(.62, 0, s * -.06)], [.34, .28, .22], cast, [.3, .28, .25]) for p, s in zip(LOWER, (1, -1))]
put('front_lower_arm', arm, [eye(p, .38, .32, cast) for p in LOWER], eye(SHOCK, .27, .25, cast), rod(SHOCK - V(0, 0, .45), SHOCK + V(0, 0, .45), .1, steel))
put('front_lower_arm_bolts', [through(p, .52, (0, 0, -1), .14) for p in LOWER])
put('front_lower_arm_eccentrics', [rod(p + V(0, .07, s * .48), p + V(0, .07, s * .52), .3, zinc, 28) for p in LOWER for s in (-1, 1)])
put('front_upper_arm', [tube('tool', [p, (5.75, 7.17, p[2] * 1.02), (6.5, 7.17, p[2] * .72 + .05), BALL_UP], [.14, .15, .15, .15], frame_black, [.2, .14, .14, .16]) for p in UPPER],
    rod(BALL_UP - V(0, .17, 0), BALL_UP + V(0, .16, 0), .25, frame_black, 28), rod(BALL_UP, BALL_UP - V(0, .44, 0), .06, steel), [eye(p, .24, .17, frame_black) for p in UPPER])
for name, p, q in (('front', UPPER[0], 1), ('rear', UPPER[1], -1)):
    put(f'front_upper_arm_bolt_{name}', through(p, .29, (0, 0, -q), .12))
knuckle = [lathe([(.62, 7.95), (1.08, 7.95), (1.08, 8.28), (.62, 8.28)], y0, 0, cast),
           tube('tool', [(8.0, 5.0, 0), (7.92, 5.4, -.04), (7.6, 5.82, -.08), (7.22, 6.3, -.1), (7.06, 6.6, -.1), (6.86, 6.82, -.1)], [.27, .27, .25, .22, .2, .2], cast, [.5, .42, .33, .27, .22, .2]),
           rod(BALL_UP - V(0, .44, 0), BALL_UP - V(0, .19, 0), .24, cast, 24),
           [tube('tool', [(8.12, 3.5, s * .72), (8.1, 3.05, s * .8), (8.06, 2.7, s * .72), (7.98, 2.42, s * .45), (7.87, 2.36, 0)], [.2, .19, .18, .17, .15], cast, [.3, .27, .25, .22, .2]) for s in (-1, 1)],
           rod(BALL_LOW - V(0, .51, 0), BALL_LOW - V(0, .34, 0), .29, cast, 28),
           tube('tool', [(8.1, 4.1, .9), (7.9, 4.0, 1.25), (7.55, 3.97, 1.5)], [.24, .18, .17], cast), rod(TIE - V(0, .47, 0), TIE - V(0, .2, 0), .22, cast, 24)]
MID, HALF_A = 140, 43
xk = hub - .678 - .42
for q in (MID - HALF_A + 5, MID + HALF_A - 5):
    p = V(*around(y0, 0, 1.32, q, 0))
    knuckle += [rod(p + V(xk - .3, 0, 0), p + V(xk, 0, 0), .2, cast, 24), tube('tool', [V(*around(y0, 0, .95, q, 8.05)), p + V(xk - .14, 0, 0)], .17, cast)]
put('front_knuckle', knuckle)
put('front_lower_ball_nut', nut(BALL_LOW - V(0, .51, 0), (0, -1, 0), .12))
put('front_upper_ball_nut', nut(BALL_UP - V(0, .44, 0), (0, -1, 0), .1, .12, .06))
put('front_hub', lathe([(.3, 8.0), (.58, 8.0), (.58, 8.315), (.86, 8.315), (.86, 8.4), (.6, 8.44), (.55, 8.86), (.85, 8.88), (.85, hub - .09), (.4, hub - .09), (.4, hub + .12), (.3, hub + .12)], y0, 0, steel), studs(hub, 0))
put('front_hub_bolts', [bolt(around(y0, 0, .8, q, 7.95), (-1, 0, 0), .09, .4) for q in (90, 210, 330)])

# 4-Corner Active-Level Front Air Strut (Off-Road Extra-HD lower damper + rolling-lobe air spring sleeve + aluminum canister + air line fitting)
d = (TOP - SHOCK) / np.linalg.norm(TOP - SHOCK)
L_strut = np.linalg.norm(TOP - SHOCK)
put('front_shock',
    [box((SHOCK[0] - .2, SHOCK[1] - .24, SHOCK[2] + s * .34 - .05), (SHOCK[0] + .2, SHOCK[1] + .62, SHOCK[2] + s * .34 + .05), frame_black) for s in (-1, 1)],
    box((SHOCK[0] - .23, SHOCK[1] + .52, SHOCK[2] - .4), (SHOCK[0] + .21, SHOCK[1] + .64, SHOCK[2] + .4), frame_black),
    rod(SHOCK + d * .55, SHOCK + d * 2.55, .30, frame_black, 32),
    rod(SHOCK + d * 2.35, SHOCK + d * 2.65, .44, aluminum, 32))
air_pts = [SHOCK + d * t for t in np.linspace(2.55, L_strut - .45, 13)]
air_rads = [.46, .58, .66, .64, .69, .65, .70, .66, .69, .65, .67, .63, .58]
put('front_air_spring',
    tube('tool', air_pts, air_rads, air_bag_rubber, sides=32, bend=False),
    rod(SHOCK + d * (L_strut - 1.65), SHOCK + d * (L_strut - .40), .70, frame_black, 32),
    rod(SHOCK + d * (L_strut - .42), SHOCK + d * (L_strut - .26), .64, aluminum, 32),
    rod(TOP - d * .32 + V(-.52, .08, .28), TOP - d * .32 + V(-.74, .08, .42), .08, copper, 16),
    tube('tool', [TOP - d * .32 + V(-.72, .08, .40), TOP + V(-.88, -.35, .62), (4.65, 6.8, .9)], .035, black, sides=10))
put('front_shock_mount', tube('tool', [TOP - d * .30, TOP - d * .10, TOP - V(0, .01, 0)], [.66, .56, .52], aluminum, sides=32, bend=False))
put('front_shock_nuts', [nut(TOP + V(.38 * math.cos(q), .1, .38 * math.sin(q)), (0, 1, 0), .075) for q in np.radians((90, 210, 330))])
put('front_shock_rod_nut', nut(TOP + V(0, .1, 0), (0, 1, 0), .09))
put('front_shock_bolt', through(SHOCK, .39, (0, 0, -1), .13))

bar = [(0, 3.1, -2.95), (2.0, 3.1, -2.95), (2.7, 3.25, -2.98), (3.5, 3.8, -3.08), (4.05, BAR[1], BAR[2]), (4.6, BAR[1], BAR[2]), (5.25, 4.0, -2.7), (5.6, 4.1, -1.8), (5.6, LINK[1], LINK[2])]
put('front_stabilizer_bar', tube('tool', [(-x, y, z) for x, y, z in bar[:0:-1]] + bar, .15, steel), [rod((s * 5.45, LINK[1], LINK[2]), (s * 5.7, LINK[1], LINK[2]), .2, steel) for s in (-1, 1)], twin=False)
put('front_stabilizer_bushings', rod(BAR - V(.24, 0, 0), BAR + V(.24, 0, 0), .24, rubber))
put('front_stabilizer_brackets', prism([(BAR[2] - .22, BAR[1] - .27), (BAR[2] + .22, BAR[1] - .27), (BAR[2] + .28, 4.09), (BAR[2] + .4, 4.09), (BAR[2] + .4, 4.17), (BAR[2] - .4, 4.17), (BAR[2] - .4, 4.09), (BAR[2] - .28, 4.09)], 'x', BAR[0] - .2, BAR[0] + .2, frame_black))
put('front_stabilizer_bolts', [bolt((BAR[0], 4.09, BAR[2] + s * .335), (0, -1, 0), .06, .35) for s in (-1, 1)])
put('front_stabilizer_link', rod(LINK - V(.02, 1.0, 0), LINK - V(0, .1, 0), .08, steel), rod(LINK - V(.15, 0, 0), LINK + V(.14, 0, 0), .16, steel), rod((LINK[0], 2.95, LINK[2]), (LINK[0], 3.2, LINK[2]), .19, rubber), rod((LINK[0], 2.55, LINK[2]), (LINK[0], 3.2, LINK[2]), .055, steel))
put('front_stabilizer_link_nut_upper', nut(LINK - V(.4, 0, 0), (-1, 0, 0), .09))
put('front_stabilizer_link_nut_lower', nut((LINK[0], 2.55, LINK[2]), (0, -1, 0), .09))
banjo, _ = brakes('front', hub, 0, 1.89, .30, .678, MID, HALF_A, 2, MID)
shield('front_shield', 8.285, 0, MID + HALF_A + 4 - 360, MID - HALF_A - 4, .62, 1.92)
hose('front_hose', banjo, [(7.2, 5.5, -1.7), (6.6, 6.0, -2.05), (5.8, 6.35, -2.1), tuple(HOSE_F + V(.08, 0, 0))], box(HOSE_F - V(.05, .4, .1), HOSE_F + V(-.02, .1, .1), steel))
put('front_hose_bolt', bolt(HOSE_F - V(.03, .3, 0), (1, 0, 0), .06, .2))

# ---- rear corner (5-link + 4-Corner Rear Air Springs + Off-Road Extra-HD shocks + closed-loop air compressor & reservoir)
start('rear_corner')
hub = HUB[1]
tubes = [rod((-8.05, y0, AXLE), (8.05, y0, AXLE), .43, frame_black, 32),
         tube('tool', [(x, y0, AXLE) for x in (-1.7, -1.1, -.6, .6, 1.1, 1.7)], [.45, .62, .68, .68, .62, .45], frame_black, sides=36, bend=False),
         prism([(COVER_R * math.cos(a), y0 + COVER_R * math.sin(a)) for a in np.radians(np.arange(22.5, 360, 45))], 'z', AXLE - .72, AXLE - .5, frame_black),
         tube('tool', [(0, y0, AXLE + z) for z in (-.55, .1, .7, 1.4, 2.0)], [1.08, 1.05, .8, .5, .42], frame_black, sides=32, bend=False)]
put('rear_jack_bracket', [prism([(AXLE + .35, 4.35), (AXLE + .1, 3.7), (LCA[1][2] - .15, LCA[1][1] - .3), (LCA[1][2] + .3, LCA[1][1] - .2), (LCA[1][2] + .3, LCA[1][1] + .3)], 'x', LCA[1][0] + s * .33 - .05, LCA[1][0] + s * .33 + .05, frame_black) for s in (-1, 1)])
side = [prism([(AXLE - .3, 4.3), (AXLE + .4, 4.2), (UCA[1][2] + .3, UCA[1][1] + .1), (UCA[1][2] + .1, UCA[1][1] + .3), (UCA[1][2] - .25, UCA[1][1] + .25)], 'x', UCA[1][0] + s * .33 - .05, UCA[1][0] + s * .33 + .05, frame_black) for s in (-1, 1)]
side += [prism([(AXLE + .3, 4.3), (AXLE + .1, 3.7), (DAMPER[0][2] - .1, DAMPER[0][1] - .3), (DAMPER[0][2] + .3, DAMPER[0][1] - .2), (DAMPER[0][2] + .25, DAMPER[0][1] + .3)], 'x', DAMPER[0][0] + s * .28 - .04, DAMPER[0][0] + s * .28 + .04, frame_black) for s in (-1, 1)]
side += [rod(SPRING - V(0, .3, 0), SPRING, .66, frame_black, 32), box((REAR_BAR[0] - .25, 3.25, AXLE - .7), (REAR_BAR[0] + .25, 4.15, AXLE - .3), frame_black)]
side += [lathe([(.4, 7.72), (.95, 7.72), (.95, 7.84), (.4, 7.84)], y0, AXLE, frame_black)]
R_MID, R_HALF = 180, 34
xr = hub - .70 - .42
for q in (R_MID - R_HALF + 5, R_MID + R_HALF - 5):
    p = V(*around(y0, AXLE, 1.32, q, 0))
    side += [rod(p + V(xr - .3, 0, 0), p + V(xr, 0, 0), .2, frame_black, 24), tube('tool', [V(*around(y0, AXLE, .75, q, 7.78)), p + V(xr - .15, 0, 0)], .14, frame_black)]
side = one('side', side)
side = both(side)
put('rear_axle_housing', tubes, side, [box((TRACKBAR[0][0] - .3, 4.05, TRACKBAR[0][2] + s * .3 - .04), (TRACKBAR[0][0] + .3, TRACKBAR[0][1] + .3, TRACKBAR[0][2] + s * .3 + .04), frame_black) for s in (-1, 1)],
    box((TRACKBAR[0][0] - .32, 4.11, AXLE - 1.71), (TRACKBAR[0][0] + .32, 4.35, AXLE - .2), frame_black), twin=False)
put('rear_axle_flange', lathe([(.1, 8.0), (.36, 8.0), (.36, hub - .25), (.85, hub - .22), (.85, hub - .09), (.4, hub - .09), (.38, hub + .1), (.1, hub + .1)], y0, AXLE, steel), studs(hub, AXLE))
for name, (a, b), r in (('lower', LCA, .2), ('upper', UCA, .17)):
    put(f'rear_{name}_arm', tube('tool', [a, a + (b - a) * .12, a + (b - a) * .88, b], [.17, r, r, .17], frame_black, [r, r * .8, r * .8, r], sides=20, bend=False), [eye(p, .27, .24, frame_black, (1, 0, 0)) for p in (a, b)])
    put(f'rear_{name}_arm_bolts', [through(p, .39, (-1, 0, 0), .13) for p in (a, b)])

# 4-Corner Active-Level Rear Air Spring
ys_bag = np.linspace(SPRING[1] + .05, SPRING_TOP - .05, 11)
rs_bag = [.62, .72, .80, .74, .82, .75, .82, .76, .80, .72, .64]
put('rear_air_spring',
    rod(SPRING, SPRING + V(0, .35, 0), .64, aluminum, 32),
    tube('tool', [(SPRING[0], y, SPRING[2]) for y in ys_bag], rs_bag, air_bag_rubber, sides=32, bend=False),
    rod((SPRING[0], SPRING_TOP - .14, SPRING[2]), (SPRING[0], SPRING_TOP, SPRING[2]), .68, aluminum, 32),
    rod((SPRING[0] - .55, SPRING_TOP - .12, SPRING[2]), (SPRING[0] - .82, SPRING_TOP - .12, SPRING[2]), .07, copper, 14),
    tube('tool', [(SPRING[0] - .8, SPRING_TOP - .12, SPRING[2]), (4.5, 6.75, SPRING[2] + .8), (4.3, 6.3, AXLE + 4.5)], .035, black, sides=10))
put('air_suspension_compressor',
    box((-4.15, 4.95, AXLE + 7.2), (-2.65, 5.95, AXLE + 9.4), frame_black),
    rod((-3.4, 5.45, AXLE + 8.3), (-3.4, 5.45, AXLE + 9.7), .48, cast, 24),
    box((-2.65, 5.15, AXLE + 7.6), (-2.1, 5.75, AXLE + 8.7), aluminum),
    rod((-1.6, 5.55, AXLE + 5.8), (-1.6, 5.55, AXLE + 10.6), .58, aluminum, 28),
    [rod((-1.6, 5.55, z), (-1.6, 5.55, z + .15), .62, frame_black, 28) for z in (AXLE + 6.6, AXLE + 9.6)],
    twin=False)

a, b = DAMPER
d = (b - a) / np.linalg.norm(b - a)
put('rear_shock', rod(a + d * .2, a + d * 2.1, .25, steel, 28), rod(a + d * 1.9, b - d * .25, .30, frame_black, 28), rod(b - d * .3, b + V(0, .05, 0), .07, steel), rod(b - V(0, .02, 0), b + V(0, .27, 0), .05, steel), eye(a, .24, .2, steel, (1, 0, 0)))
put('rear_shock_bushing', rod(b - V(0, .16, 0), b, .2, rubber), rod(b + V(0, .1, 0), b + V(0, .24, 0), .2, rubber), rod(b + V(0, .24, 0), b + V(0, .27, 0), .2, zinc))
put('rear_shock_nut', nut(b + V(0, .27, 0), (0, 1, 0), .08))
put('rear_shock_bolt', through(a, .33, (-1, 0, 0), .12))
a, b = TRACKBAR
put('rear_track_bar', tube('tool', [a, a + (b - a) * .08, a + (b - a) * .92, b], .15, frame_black, bend=False), [eye(p, .24, .2, frame_black) for p in (a, b)], twin=False)
put('rear_track_bar_bolt_axle', through(a, .35, (0, 0, 1), .13), twin=False)
put('rear_track_bar_bolt_frame', through(b, .35, (0, 0, 1), .13), twin=False)
bar = [(0, 2.75, AXLE - 1.35), (1.3, 2.75, AXLE - 1.35), (2.3, 3.55, AXLE - .95), tuple(REAR_BAR - V(1, 0, 0)), tuple(REAR_BAR), (5.3, 3.7, AXLE - .98), (5.9, 3.85, AXLE - 1.6), tuple(REAR_LINK[0] + V(.33, 0, 0))]
put('rear_stabilizer_bar', tube('tool', [(-x, y, z) for x, y, z in bar[:0:-1]] + bar, .14, steel), [rod(V(s, 1, 1) * (REAR_LINK[0] + V(.18, 0, 0)), V(s, 1, 1) * (REAR_LINK[0] + V(.48, 0, 0)), .19, steel) for s in (-1, 1)], twin=False)
_, y, z = REAR_BAR
put('rear_stabilizer_bushings', rod(REAR_BAR - V(.22, 0, 0), REAR_BAR + V(.22, 0, 0), .2, rubber))
put('rear_stabilizer_brackets', prism([(z - .24, y - .2), (z - .24, y + .2), (z + .16, y + .24), (z + .16, y + .38), (z + .22, y + .38), (z + .22, y - .38), (z + .16, y - .38), (z + .16, y - .24)], 'x', REAR_BAR[0] - .18, REAR_BAR[0] + .18, frame_black))
put('rear_stabilizer_bolts', [bolt((REAR_BAR[0], y + s * .31, z + .16), (0, 0, -1), .055, .25) for s in (-1, 1)])
a, b = REAR_LINK
put('rear_stabilizer_link', rod(a, b, .08, steel), rod(a - V(.12, 0, 0), a + V(.18, 0, 0), .16, steel), eye(b, .2, .15, steel, (1, 0, 0)))
put('rear_stabilizer_link_nut', nut(REAR_LINK[0] + V(.48, 0, 0), (1, 0, 0), .085))
put('rear_stabilizer_link_bolt', bolt(b + V(.19, 0, 0), (1, 0, 0), .09, .6))
banjo, xr0 = brakes('rear', hub, AXLE, 1.875, .22, .70, R_MID, R_HALF, 1, R_MID + 15)
shield('rear_shield', 7.84, AXLE, R_MID + R_HALF + 4 - 360, R_MID - R_HALF - 4, .8, 1.95)
put('rear_parking_brake_actuator', tube('tool', [(xr0 - .52, y0 - .65, AXLE - 1.72), (xr0 - .52, y0 + .05, AXLE - 1.72)], .3, dark, .24, bend=False), rod((xr0 - .85, y0 - .45, AXLE - 1.72), (xr0 - .5, y0 - .45, AXLE - 1.72), .24, dark))
hose('rear_hose', banjo, [(7.0, 4.5, AXLE - 2.1), (6.75, 5.2, AXLE - 2.0), (6.6, 6.2, AXLE - 1.7), (5.9, 6.6, AXLE - 1.6), tuple(HOSE_R + V(.05, 0, 0))], box(HOSE_R - V(.05, .38, .1), HOSE_R + V(-.02, .1, .1), steel))
put('rear_hose_bolt', bolt(HOSE_R - V(.03, .28, 0), (1, 0, 0), .06, .2))

# ---- steering & brake hydraulics
start('steering')
c = RACK
gear = [rod((-c[0], c[1], c[2]), c, .25, cast, 28), rod((-1.7, c[1], c[2]), (1.1, c[1], c[2]), .4, cast, 32), rod((-1.5, c[1] + .5, c[2] + .55), (.7, c[1] + .5, c[2] + .55), .33, dark, 28), box((-.2, c[1], c[2] - .3), (.9, c[1] + .75, c[2] + .75), cast)]
gear += [rod((s * RACK_BOLT[0], 3.3, c[2]), (s * RACK_BOLT[0], c[1], c[2]), .22, cast, 24) for s in (-1, 1)]
PINION = V(2.8, 5.0, 1.95)
gear += [rod(V(2.8, 4.1, 2.15), PINION - V(0, .1, 0), .22, cast, 24), rod(PINION - V(0, .15, 0), PINION + V(0, .15, 0), .09, steel)]
put('steering_gear', gear, twin=False)
put('steering_gear_bolts', bolt(RACK_BOLT - V(0, .01, 0), (0, -1, 0), .14, 1.2))
d = (TIE - c) / np.linalg.norm(TIE - c)
put('steering_boot', tube('tool', [c - V(.15, 0, 0) + d * t for t in np.linspace(0, 1.15, 24)], [.26 - .1 * i / 23 + (.035 if i % 2 else -.02) for i in range(24)], rubber, sides=24, bend=False))
put('steering_tie_rod_inner', rod(c + d * .1, TIE - d * .85, .09, steel), rod(c - d * .1, c + d * .25, .2, steel))
put('steering_tie_rod_nut', tube('tool', [TIE - d * 1.12, TIE - d * .98], .17, zinc, sides=6))
put('steering_tie_rod_outer', tube('tool', [TIE - d * .98, TIE - d * .3, TIE], [.13, .13, .2], steel, bend=False), rod(TIE - V(0, .13, 0), TIE + V(0, .2, 0), .23, steel, 24), rod(TIE - V(0, .2, 0), TIE - V(0, .1, 0), .17, rubber), rod(TIE, TIE - V(0, .47, 0), .06, steel))
put('steering_tie_rod_end_nut', nut(TIE - V(0, .47, 0), (0, -1, 0), .1))
KNEE, BULKHEAD = V(4.0, 6.7, 1.0), V(4.5, 8.9, -4.18)
s, t = (KNEE - PINION) / np.linalg.norm(KNEE - PINION), (BULKHEAD - KNEE) / np.linalg.norm(BULKHEAD - KNEE)
put('steering_shaft', rod(PINION - V(0, .02, 0), PINION + V(0, .3, 0), .17, steel), tube('tool', [PINION + V(0, .22, 0), PINION + V(0, .22, 0) + s * .35], .14, steel), rod(PINION + V(0, .25, 0) + s * .2, KNEE, .09, steel),
    rod(KNEE - s * .2, KNEE + s * .08, .14, steel), rod(KNEE - t * .08, KNEE + t * .22, .14, steel), rod(KNEE, BULKHEAD, .09, steel), rod(KNEE + t * 2.6, BULKHEAD, .13, steel), rod(BULKHEAD - t * .15, BULKHEAD, .32, rubber), twin=False)
put('steering_shaft_bolt', bolt(PINION + V(.17, .14, 0), (1, 0, 0), .06, .34), twin=False)
B = V(3.6, 11.0, -4.18)
put('brake_booster', tube('tool', [B + V(0, 0, z) for z in (0, .25, .4, .95, 1.05, 1.6, 1.8)], [.9, 1.15, 1.3, 1.3, 1.22, 1.1, .55], frame_black, sides=48, bend=False), twin=False)
put('master_cylinder', rod(B + V(0, 0, 1.92), B + V(0, 0, 3.5), .24, cast, 24), box(B + V(-.52, -.17, 1.8), B + V(.52, .17, 1.94), cast), [rod(B + V(-.2, .15, z), B + V(-.38, .15, z), .09, cast) for z in (2.5, 3.1)], twin=False)
put('master_cylinder_nuts', [nut(B + V(x, 0, 1.94), (0, 0, 1), .08) for x in (-.4, .4)], twin=False)
bottle = m.material('brake_bottle', (.72, .73, .68), 0, .4)
walls = lambda w, h: [(B[0] + x, B[2] + 2.75 + z) for x, z in round_off([(-w, -h), (w, -h), (w, h), (-w, h)], .12)]
put('brake_reservoir', loft('tool', [[(x, B[1] + y, z) for x, z in walls(w, h)] for y, w, h in ((.2, .25, .5), (.45, .28, .55), (.5, .5, .85), (1.1, .5, .85), (1.18, .42, .75))], bottle), loft('tool', [[(x, B[1] + y, z) for x, z in walls(.54, .89)] for y in (.79, .84)], bottle),
    [box(B + V(.49, y, 2.35), B + V(.515, y + .025, 2.75), black) for y in (.62, .98)], plug(B + V(.27, .33, 2.7), (1, 0, 0), w=.18, h=.14), twin=False)
put('brake_reservoir_cap', rod(B + V(0, 1.17, 3.0), B + V(0, 1.4, 3.0), .3, amber, 28), [rod(B + V(.3 * math.cos(q), 1.19, 3.0 + .3 * math.sin(q)), B + V(.3 * math.cos(q), 1.39, 3.0 + .3 * math.sin(q)), .025, amber, 8) for q in np.radians(np.arange(0, 360, 20))], rod(B + V(0, 1.4, 3.0), B + V(0, 1.42, 3.0), .22, amber, 28), twin=False)

for name, parts_ in groups.items():
    finish(f'{OUT}/{name}.glb', parts_)
