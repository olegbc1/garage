"""Builds body.glb and wheels.glb for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4 Night Edition (Serrano-Green Metallic).
Run from the repo folder: python3 car-src/ram-1500-2027/build.py OUT_FOLDER [--pictures]"""
import functools

import shapes
from shapes import *  # noqa: F403
from mathutils import Vector
from mathutils.bvhtree import BVHTree

cut = functools.partial(shapes.cut, first='MANIFOLD')

OUT = sys.argv[1]
FRONT = 9.98
REAR = FRONT - LENGTH                                        # -51.44 (22.6 cm longer 6'4" box)
DZ = REAR - (-49.18)                                         # -2.26 rearward stretch from 5'7" box
BOX_END = REAR + .75                                         # -50.69


@functools.cache
def surface(skin, g):
    o = triangles(skin('tool', g, paint))
    tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(f.vertices) for f in o.data.polygons])
    bpy.data.objects.remove(o)
    return tree


def lay(o, skin, axis, lo, hi, g, t, grid=0):
    out = Vector(at(*(float(axis == a) for a in 'xyz')))
    if grid:
        b = bmesh.new()
        b.from_mesh(o.data)
        for way in (Vector(at(*(float(a == c) for a in 'xyz'))) for c in 'xyz' if c != axis):
            along = [v.co @ way for v in b.verts]
            for k in np.arange(min(along) + grid / 2, max(along), grid):
                bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=way * float(k), plane_no=way)
        b.to_mesh(o.data)
        b.free()
    for v in triangles(o).data.vertices:
        far = v.co @ out
        v.co = surface(skin, g if far > (lo + hi) / 2 else g - t).ray_cast(v.co + out * (hi + 1 - far), -out)[0]
    return o


def badge(text, skin, place, w, h, stroke, axis, lo, hi, mat, g, t, gap=.25):
    return lay(recolor(word(text, place, w, h, stroke, axis, lo, hi, gap, mat), mat), skin, axis, lo, hi, g, t)


# Lower body curves stretched for 6'4" box (cab identical from -29.2 forward)
TOP = [(0, 14.0), (-3, 13.8), (-5, 13.7), (-8, 13.75), (-29.2, 13.75), (-29.6, 13.95), (REAR, 14.12)]
HALF = [(3, 10.05), (2, 10.06), (0, 10.03), (-3, 10.06), (-6, 10.1), (-15, 10.12), (-22, 10.145), (-28.5, 10.12),
        (-29.6, 10.0), (-34.5, 10.02), (-41.3, 10.02), (-44.3, 9.92), (-47.8, 9.72), (REAR, 9.55)]
LOW = [(FRONT, 6.6), (5.4, 6.6), (4.6, 3.95), (-41.5 + DZ, 3.95), (-42.5 + DZ, 5.0), (REAR, 5.0)]
CREASE = [(FRONT, 7.6), (-4, 7.35), (-10, 6.85), (-18, 6.65), (-26, 6.95), (-31, 7.4), (REAR, 7.5)]
DEEP = [(FRONT, 0), (-4.6, 0), (-6.6, .15), (-43 + DZ, .15), (-46 + DZ, .08), (REAR, .08)]
UP = .15
up = lambda points: [(a, y + UP) for a, y in points]
soft = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def plan(points, w):
    P = np.array(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0, s[-1], 600)
    P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]
    k = int(w / u[1])
    far = np.r_[2 * P[0] - P[k:0:-1], P, P[-2:-k - 2:-1] * (-1, 1)]
    weight = np.hanning(2 * k + 3)[1:-1]
    P = np.c_[[np.convolve(far[:, i], weight / weight.sum(), 'valid') for i in (0, 1)]].T
    n = np.gradient(P, axis=0) @ np.array([[0, 1], [-1, 0]]) * (-1, -1)
    n = n / np.linalg.norm(n, axis=1)[:, None]
    n = n * np.sign(n[300, 1])
    return P, n, np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


NOSE, NOSE_N, NOSE_S = plan([(10.06, 2), (9.99, 3.3), (9.75, 4.65), (9.33, 5.8), (8.28, 7.15), (6.6, 8.45), (5.1, 9.14), (3.9, 9.42), (2, 9.63), (0, 9.7)], .9)
nose_z = lambda x: np.interp(np.abs(x), NOSE[::-1, 0], NOSE[::-1, 1])
DOME = [(9.7, 11.23), (9.58, 11.32), (9.45, 11.49), (9.35, 11.62), (9.2, 11.77), (9.04, 11.89), (8.62, 12.17), (8.11, 12.46), (7.53, 12.71), (7.11, 12.87), (6.52, 13.03), (5.81, 13.18), (4.8, 13.36), (3.46, 13.51), (2.12, 13.67), (.44, 13.84), (-1.45, 14.0), (-4, 14.05)]
SHUT = [(6.35, 11.38), (5.81, 11.52), (4.97, 11.68), (3.75, 11.82), (2.03, 12.0), (-.19, 12.16), (-2.58, 12.34), (-4, 12.6)]
SHUT_X = [(8.9, 6.3), (6.5, 8.37), (4.07, 8.66), (1.55, 8.87), (-.97, 9.12), (-4, 9.18)]
RISE = {'in': [(9, 3.0), (6.8, 3.21), (2.9, 3.54), (-1, 3.84), (-2.3, 3.96)], 'out': [(9, 3.7), (6.6, 4.13), (2.8, 4.55), (-.55, 4.82), (-1.6, 4.93)], 'high': [(9.2, .05), (8, .18), (5, .31), (-2, .42)]}
RIDGE = [(9, 5.3), (6.5, 6.2), (3, 7.0), (-1, 7.6)]
CHANNEL = [(9.4, .22), (2, .12), (-1.7, 0)]


def hood_top(x, z):
    x = np.abs(np.asarray(x, float))
    def base(x):
        d = np.maximum(nose_z(x) - z, 0)
        return np.interp(z + (NOSE[-1, 1] - nose_z(x)) * np.clip(1 - d / 5, 0, 1), *zip(*sorted(DOME))), d
    y, d = base(x)
    a, b, high, r, q = curve(z, RISE['in']), curve(z, RISE['out']), curve(z, RISE['high']), curve(z, RIDGE), curve(z, SHUT_X)
    y = y - curve(z, CHANNEL) * (1 - soft((x - .35) / .47)) - high * np.clip((x - a) / (b - a), 0, 1)
    k = soft((z - 5.5) / 1.5)
    fall = k * (.1 + .32 * soft(d / .6)) + (1 - k) * (base(np.array([q]))[0][0] - high - curve(z, SHUT))
    return y - fall * soft((x - r) / (q - r)) + UP


SIDE, OVER = 19, 44


def up_the_side(P, z):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    c = float(np.interp(max(smooth(z, CREASE, 1.5), curve(z, LOW) + .75), P[:7, 1], s[:7]))
    u = np.r_[np.linspace(0, c - .05, 9), np.linspace(c + .05, s[7], 10)]
    if len(P) > 8:
        u = np.r_[u, np.linspace(s[7], s[-1], OVER + 1)[1:]]
    P = np.c_[np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])]
    for _ in range(2):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    P[:9, 0] -= smooth(z, DEEP) * np.linspace(.55, 1, 9)
    return P


def rear_ring(z, g):
    w, top = smooth(z, HALF) + g, smooth(z, TOP, .35) + g
    w -= .45 * (1 - math.sqrt(1 - np.clip(1 - (z + g - BOX_END) / .7, 0, 1) ** 2))
    low = curve(z, LOW)
    hood = min(max((z + 5) / 3, 0), 1)
    side = [(w - .75, low - g), (w - .3, low + .25), (w - .22, max(5.2, low + .4)), (w - .08, max(6.3, low + .6)), (w - .1, max(6.9, low + .8)), (w - .03, min(8.6, top - 2.9)), (w, min(10.1, top - 2.4)), (w - .06, min(10.9, top - 2.0)),
            (w - .23, min(11.6, top - 1.6)), (w - .38, min(12.4, top - 1.1)), (w - .52 - .15 * hood, top - .55 - .5 * hood), (w - .72 - .5 * hood, top - .22 - .3 * hood), (w - 1.1 - 1.2 * hood, top - .05 - .1 * hood), (w - 3.4, top + .02), (w * .3, top + .08 + .1 * hood), (.02, top + .08 + .1 * hood)]
    return up_the_side(np.array(side), z)


def front_ring(x, z, nx, nz, g):
    low, edge = curve(z, LOW), min(curve(z, SHUT_X), x - .3 * nx - .001)
    top = float(hood_top(edge, z))
    h = curve(z, [(-2, 2.2), (2, 2.0), (4.5, 1.2), (6.9, .3)]) * nx + .001
    side = up_the_side(np.array([(-.75, low - g), (-.3, low + .25), (-.22, max(5.2, low + .4)), (-.08, max(6.3, low + .6)), (-.1, max(6.9, low + .8)), (-.02, 8.2), (0, min(9.4, top + g - h - .2)), (0, top + g - h)]), z)
    out, y = side[:, 0], side[:, 1]
    corner = soft((x - 7.3) / 1.8) * soft((z - 2.2) / 2)
    out = out + g + corner * .14 * soft((9.35 - y) / .7) - (1 - corner) * nz ** 2 * .29 * np.clip((11.2 - y) / 4, 0, 1)
    P = [(max(x + nx * q, .008), v, z + nz * q) for q, v in zip(out, y)]
    a, k = np.linspace(0, math.pi / 2, 9)[1:], float(soft((z - 5.5) / 2.5))
    P += [(max(.008, edge + (x - edge) * math.cos(q) + nx * g * max(math.cos(q), k)), top + g - h * (1 - math.sin(q)), z + nz * g) for q in a]
    keys = [edge, curve(z, RIDGE), curve(z, RISE['out']), curve(z, RISE['in']), .82, .35, .02]
    keys = [min(k, edge * q) for k, q in zip(keys, (1, .82, .62, .48, .15, .06, .01))]
    xs = np.concatenate([np.linspace(p, q, n + 1)[1:] for p, q, n in zip(keys, keys[1:], (9, 6, 6, 8, 4, 3))])
    return np.array(P + [(max(.004, p + nx * g * k * p / edge), v + g, z + nz * g) for p, v in zip(xs, hood_top(xs, z))])


def skin_ring(z, g, i=None):
    if i is not None:
        P = front_ring(*NOSE[i], *NOSE_N[i], g)
    else:
        P, k = None, float(soft((-2 - z) / 2.8))
        if k < 1:
            P = front_ring(smooth(z, HALF), z, 1, 0, g)
        if k > 0:
            q = rear_ring(z, g)
            q = np.c_[q, np.full(len(q), z)]
            P = q if P is None else P * (1 - k) + q * k
    return [tuple(p) for p in P] + [(-x, y, z) for x, y, z in P[::-1]]


def lower(name='body', g=0, mat=paint, rear=BOX_END):
    zs = np.r_[rear - g + np.array([0, .04, .12, .24, .4, .58]), np.linspace(rear + .8, -5, 64), np.linspace(-4.6, 1.8, 26)] if rear < -5 else np.linspace(rear, 1.8, 6)
    steps = [int(np.argmin(abs(NOSE_S - s))) for s in np.linspace(0, NOSE_S[-1] - .012, 72)]
    return loft(name, [skin_ring(z, g) for z in zs] + [skin_ring(0, g, i) for i in steps], mat)


front_skin = functools.partial(lower, rear=1)
wall = lambda z0, z1, y0, y1, x0, x1, mat=paint: prism([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], 'x', x0, x1, mat)
parts = {}


def panel(name, *pieces, twin=False):
    o = one(name, *pieces)
    parts[name] = o
    if twin:
        parts[name + '_r'] = both(o)[1]
    return o


# ---- lower body + 6'4" box hollowing
body = triangles(lower())
ARCH, TOP_ARCH = 5.38, TIRE + .32
ARCH_F = up([(5.2, 2.5), (5.2, 3.67), (5.03, 4.34), (4.93, 4.93), (4.76, 5.44), (4.61, 5.98), (4.38, 6.62), (4.17, 6.95), (3.92, 7.42), (3.63, 7.84), (3.17, 8.4), (2.58, 8.78), (1.74, 9.07), (.86, 9.23), (0, 9.26), (-.82, 9.25), (-1.74, 9.12),
             (-2.58, 8.84), (-3.25, 8.32), (-3.67, 7.78), (-3.96, 7.35), (-4.36, 6.49), (-4.63, 5.7), (-4.91, 4.62), (-5.03, 3.9), (-5.1, 2.5)])
for z in (0, -BASE):
    for s in (1, -1):
        if not z:
            cut(body, prism(ARCH_F, 'x', *sorted((s * 6.6, s * 12))))
            continue
        cut(body, prism(circle(z, TOP_ARCH, ARCH, 72), 'x', *sorted((s * 6.6, s * 12))))
        cut(body, prism([(z - ARCH, 3), (z + ARCH, 3), (z + ARCH, TOP_ARCH), (z - ARCH, TOP_ARCH)], 'x', *sorted((s * 6.6, s * 12))))

# 6'4" box interior
hollow = prism([(-8.4, BOX_END + .6), (8.4, BOX_END + .6), (8.4, -30.1), (-8.4, -30.1)], 'y', 8.6, 16)
for s in (1, -1):
    cut(hollow, prism(circle(-BASE, TOP_ARCH, 5.65), 'x', *sorted((s * 6.45, s * 9))))
cut(body, hollow)

# Hollow underhood and underbody
bay = cut(triangles(lower('tool', -.3, dark)), prism([(-4.2, 0), (9.45, 0), (9.45, 20), (-4.2, 20)], 'x', -9.2, 9.2), 'INTERSECT')
cut(body, bay)
for z0, z1, y, x in ((-4.2, 5.4, 8, 8.9), (5.3, 6.6, 8, 7.9), (6.5, 7.9, 8, 6.3), (-29.1, -4.3, 5.3, 8.9), (BOX_END + .5, -29.6, 8.2, 9.3)):
    cut(body, wall(z0, z1, 0, y, -x, x))
for z0, z1, y, x in ((7.4, 9.2, 6.7, 5.2), (-6.2, -4.0, 5.95, 5.4), (-29.9, -27.3, 6.1, 5.6), (BOX_END - 1, BOX_END + .7, 7.2, 5.2),
                     (-24.0, -23.0, 6.3, 5.1), (-19.8, -4.0, 7.9, 1.9), (-11.0, -4.0, 8.25, 2.2), (-17.6, -12.8, 6.2, 3.4), (-29.2, -19.7, 6.3, .9)):
    cut(body, wall(z0, z1, 0, y, -x, x))
cut(body, wall(3.4, 12, 0, 7.1, -12, 12))

# Cab interior cutout
FLOOR = 6.55
room = wall(-28.75, -4.55, FLOOR, 15, -8.75, 8.75)
for z0, z1, y, x in ((-11.4, -4, 8.55, 2.5), (-20.1, -4, 8.2, 2.2)):
    cut(room, wall(z0, z1, 5, y, -x, x))
cut(body, room)
panel('bulkhead', recolor(cut(wall(-4.35, -4.18, 5.72, 12.6, -7.2, 7.2, frame_black), wall(-5, -4, 5, 8.25, -2.2, 2.2, frame_black)), frame_black))
greenhouse = shell(cab, 0, .4, paint)

# ---- cab glass + dual-pane panoramic sunroof
GLASS_F = [(-7.6, 13.95), (-10.6, 16.6), (-12.2, 17.55), (-14.2, 17.95), (-16.1, 18), (-16.1, 13.95)]
GLASS_R = [(-18.2, 14), (-18.2, 18), (-24.2, 17.95), (-25.3, 17.5), (-26, 14.6), (-25.4, 14)]
TRIM = round_off([(-6.1, 13.6), (-9.9, 17), (-11.8, 17.95), (-14, 18.25), (-24.4, 18.2), (-25.8, 17.8), (-26.5, 14.4), (-25.6, 13.6)], .7)
SCREEN = round_off([(-8.2, 14.42), (8.2, 14.42), (6.7, 18.3), (-6.7, 18.3)], .5)
BACK = round_off([(-8.15, 14.4), (8.15, 14.4), (7.1, 17.95), (-7.1, 17.95)], .3)
SUNROOF = round_off([(-5.2, -13.2), (5.2, -13.2), (5.0, -25.2), (-5.0, -25.2)], .4)
cut(greenhouse, prism(inset(SCREEN, .35), 'z', -16, 0))
cut(greenhouse, prism(inset(BACK, .25), 'z', -31, -26))
cut(greenhouse, prism(inset(SUNROOF, .2), 'y', 18.2, 20.5))
panel('windshield', sheet(cab, SCREEN, 'z', -16, 0, glass, .05, .1))
panel('windshield_edge', cut(sheet(cab, SCREEN, 'z', -16, 0, black, .055, .02), prism(inset(SCREEN, .4), 'z', -16, 0)))
panel('glass_rear', sheet(cab, BACK, 'z', -31, -26, privacy, .05, .1))
# Dual-pane panoramic sunroof glass + center divider bar
sr_frame = cut(sheet(cab, SUNROOF, 'y', 18.2, 20.5, gloss_black, .04, .12), prism(inset(SUNROOF, .25), 'y', 18.0, 20.8))
sr_glass = sheet(cab, inset(SUNROOF, .2), 'y', 18.2, 20.5, privacy, .03, .08)
sr_bar = sheet(cab, [(-5.1, -19.0), (5.1, -19.0), (5.1, -19.35), (-5.1, -19.35)], 'y', 18.2, 20.5, gloss_black, .05, .06)
panel('sunroof_glass', sr_frame, sr_glass, sr_bar)


def side_door(name, outline, window):
    gap = inset(outline, .06)
    low = recolor(cut(triangles(cut(triangles(lower('tool')), triangles(lower('tool', -.22)))), prism(gap, 'x', 8.88, 12), 'INTERSECT'), paint)
    inner = cut(wall(-30, -4, 5.4, 13.6, 8.78, 8.9), prism(inset(outline, .3), 'x', 6, 12), 'INTERSECT')
    cut(inner, prism(inset(round_off(DOOR_OPENING[name[5:]], .35, 3), .06), 'x', 8.7, 8.95))
    top = cut(cut(shell(cab, 0, .32, paint), prism(gap, 'x', 6, 12), 'INTERSECT'), wall(-60, 10, 0, 13.55, 0, 12))
    hole = prism(round_off(window, .5), 'x', 6, 12)
    trim = cut(cut(sheet(cab, TRIM, 'x', 6, 12, gloss_black, .03, .3), prism(gap, 'x', 6, 12), 'INTERSECT'), prism(inset(round_off(window, .5), .02), 'x', 6, 12))
    panel(name, recolor(low, paint), recolor(inner, paint), recolor(cut(top, hole), paint), twin=True)
    panel(name + '_trim', trim, twin=True)


for s in (1, -1):
    for line in (DOOR_F, DOOR_R):
        cut(body, prism(line, 'x', *sorted((s * 8.7, s * 12))))
        cut(greenhouse, prism(line, 'x', *sorted((s * 6.2, s * 12))))
side_door('door_front', DOOR_F, GLASS_F)
side_door('door_rear', DOOR_R, GLASS_R)
panel('glass_door_front', sheet(cab, inset(round_off(GLASS_F, .5), -.12), 'x', 6, 12, glass, -.04, .1), twin=True)
panel('glass_door_rear', sheet(cab, inset(round_off(GLASS_R, .5), -.12), 'x', 6, 12, privacy, -.04, .1), twin=True)


# ---- front end: steel sport hood, Night Edition black grille, LED projector headlamps
def spot(x=None, z=None):
    return float(np.interp(-x, -NOSE[:, 0], NOSE_S) if z is None else np.interp(z, NOSE[:, 1], NOSE_S))


def wrap(low, high, mat=dark, lo=-1.7, hi=.8):
    low, high = sorted(low), sorted(high)
    s0, s1 = max(low[0][0], high[0][0]), min(low[-1][0], high[-1][0])
    ss = sorted({s0, s1, *np.linspace(s0, s1, 40), *(s for s, _ in low + high if s0 < s < s1)})
    ss = [s for i, s in enumerate(ss) if not i or s - ss[i - 1] > .004]
    rings = []
    for s in ss:
        i = min(int(np.searchsorted(NOSE_S, s)), len(NOSE_S) - 1)
        (x, z), (nx, nz) = NOSE[i], NOSE_N[i]
        y0 = np.interp(s, *zip(*low))
        y1 = max(np.interp(s, *zip(*high)), y0 + .004)
        rings.append([(x + nx * q, y, z + nz * q) for q, y in ((lo, y0), (hi, y0), (hi, y1), (lo, y1))])
    return loft('tool', rings, mat)


def around(low, high, mat, g, t):
    return recolor(cut(shell(front_skin, g, t, mat), wrap(low, high, mat, g - t - .3), 'INTERSECT'), mat)


def outside(o, x):
    mat = o.data.materials[0]
    return recolor(cut(o, prism([(-62, 0), (12, 0), (12, 25), (-62, 25)], 'x', x, 14, mat), 'INTERSECT'), mat)


def mirror(points):
    return points + [(-x, y) for x, y in points[::-1] if x > .001]


def inset_half(points, d):
    P = inset(mirror(points), d)
    return P[:len(points)]


HOOD = [(0, 9.34), (1.36, 9.18), (3.04, 9.01), (4.3, 8.8), (5.56, 8.46), (6.52, 8.0), (7.36, 7.37), (8.28, 6.55), (8.37, 6.45), (8.66, 4.07), (8.87, 1.55), (9.12, -.97), (9.18, -2.6), (8.95, -3.4), (8.3, -3.95), (0, -3.95)]
over = lambda d, y0=10.6, mat=dark: prism(mirror(inset_half(HOOD, d)), 'y', y0, 18, mat)

hood = cut(shell(lower, 0, .28, paint), over(.05, mat=paint), 'INTERSECT')
frame_h = cut(shell(lower, -.3, .3, paint), over(.7, mat=paint), 'INTERSECT')
for s in (1, -1):
    cut(frame_h, prism(round_off([(s * x, z) for x, z in ((7.6, -2.9), (7.2, 5.4), (5.6, 7.2), (.4, 7.9), (.4, -2.9))], 1), 'y', 5, 18))
panel('hood', recolor(hood, paint), recolor(frame_h, paint))
hinge = [prism(round_off([(-3.9, 13.05), (-1.9, 13.0), (-1.9, 12.7), (-3.6, 12.45), (-4.05, 12.5)], .1), 'x', 7.45, 7.55, frame_black), rod((7.35, 12.75, -3.8), (7.7, 12.75, -3.8), .14, zinc)]
panel('hood_hinge', *hinge, twin=True)
panel('hood_latch', box((-.55, 11.1, 7.9), (.55, 11.5, 8.2), frame_black), tube('tool', [(-.25, 11.45, 8.05), (-.25, 11.75, 8.05), (.25, 11.75, 8.05), (.25, 11.45, 8.05)], .045, zinc))
cut(body, over(0))

# Night Edition gloss-black grille surround & black RAM lettering
HEADER = up([(0, 11.09), (2.26, 11.11), (5.04, 11.06), (5.31, 11.02), (5.6, 10.87), (5.81, 10.83), (6.08, 10.82), (6.59, 10.89), (7.27, 10.94), (8.26, 10.95), (8.95, 10.97), (8.75, 11.08), (8.3, 11.2), (8.3, 15), (0, 15)])
FRAME = up([(0, 10.96), (2.26, 10.98), (4.97, 10.93), (5.31, 10.9), (5.6, 10.81), (5.88, 10.78), (6.04, 10.36), (6.19, 9.81), (6.42, 9.22), (6.51, 8.9), (6.33, 8.75), (5.81, 8.13), (5.4, 7.47), (5.25, 7.41), (2.22, 7.41), (0, 7.41)])
OPEN = up([(0, 10.77), (4.96, 10.76), (5.12, 10.73), (5.27, 10.64), (5.41, 10.42), (5.53, 10.11), (5.6, 9.85), (5.68, 9.45), (5.66, 9.08), (5.55, 8.81), (5.35, 8.44), (5.17, 8.14), (4.96, 7.96), (4.75, 7.84), (4.53, 7.78), (0, 7.73)])
header = cut(sheet(front_skin, mirror(HEADER), 'z', 6.2, 12, gloss_black, .03, .3), over(-.1, mat=gloss_black))
for s in (1, -1):
    cut(header, prism(ribbon([(s * 6.62, 10.9), (s * 6.5, 12.6)], .035), 'z', 6, 12, gloss_black))
cut(body, prism(inset(mirror(HEADER), -.05), 'z', 6.2, 12))
cut(body, prism(inset(mirror(FRAME), -.07), 'z', 6, 12))
cut(body, wall(6, 12, 10.9, 11.4, -5.5, 5.5))
cut(body, wall(6, 12, 6.5, 7.65, -5.45, 5.45))
rim_g = cut(sheet(front_skin, mirror(FRAME), 'z', 6, 12, gloss_black, .02, .5), prism(mirror(OPEN), 'z', 5, 13, gloss_black))
bead_g = cut(sheet(front_skin, inset(mirror(OPEN), -.14), 'z', 6, 12, gloss_black, .1, .3), prism(inset(mirror(OPEN), .015), 'z', 5, 13, gloss_black))
panel('grille_frame', recolor(header, gloss_black), recolor(rim_g, gloss_black), recolor(bead_g, gloss_black))


def mesh_grille(outline, y0, y1, half, g, step=.35, wide=1.28):
    out = [sheet(front_skin, inset(outline, -.25), 'z', 6, 12, dark, g - .3, .1)]
    for i, y in enumerate(np.arange(y0, y1, step)):
        up_, x = [], -half - wide + (i % 2) * wide / 2
        while x < half + wide:
            up_ += [(x, .035), (x + .1, .115), (x + .54, .115), (x + .64, .035)]
            x += wide
        row = [(a, y + b) for a, b in up_] + [(a, y - b) for a, b in up_[::-1]]
        row = cut(prism(row, 'z', 6, 12, gloss_black), prism(outline, 'z', 5, 13, gloss_black), 'INTERSECT')
        out.append(recolor(cut(row, shell(front_skin, g, .22, gloss_black), 'INTERSECT'), gloss_black))
    return out


behind = [sheet(front_skin, [(-5.7, a), (5.7, a), (5.7, b), (-5.7, b)], 'z', 6, 12, dark, -.35, .05) for a, b in ((6.9, 7.75), (10.8, 11.3))]
panel('grille', *mesh_grille(inset(mirror(OPEN), -.1), 7.9, 11.1, 5.9, -.3), *behind)
panel('grille_letters', badge('RAM', front_skin, lambda u, v: (u * 1.6, 9.44 + UP + v), .885, .52, .135, 'z', 6, 12, gloss_black, .16, .42, .13))

# Bi-function LED projector headlamps with Night Edition black bezels & LED DRL strip
EYE_LOW = [(spot(6.08), 10.80), (spot(6.22), 10.24), (spot(6.39), 9.57), (spot(6.65), 8.92), (spot(7.24), 9.01), (spot(8.23), 9.15), (spot(9.05), 9.27), (spot(z=5.6), 9.3), (spot(z=5.2), 9.5), (spot(z=4.85), 9.88), (spot(z=4.6), 10.3), (spot(z=4.5), 10.6)]
EYE_TOP = [(spot(6.08), 10.82), (spot(6.56), 10.86), (spot(7.59), 10.92), (spot(8.49), 10.93), (spot(8.95), 10.93), (spot(z=5.4), 10.87), (spot(z=4.8), 10.82), (spot(z=4.55), 10.73), (spot(z=4.5), 10.62)]
eye = lambda d=0: (up([(s, y + d) for s, y in EYE_LOW]), up([(s, y - d) for s, y in EYE_TOP]))


def eye_in(d):
    s0, s1 = EYE_LOW[-1][0], EYE_LOW[0][0]
    return [[(min(max(s, s0 + d), s1 - d), y) for s, y in P] for P in eye(d)]


low_e, high_e = eye(-.07)
for q in both(wrap([(s + .3 * (i < 4), y) for i, (s, y) in enumerate(low_e)], [(s + .3 * (i < 1), y) for i, (s, y) in enumerate(high_e)])):
    cut(body, q)
bowl = cut(around(*eye_in(.03), gloss_black, -.05, 1.25), wrap(*eye_in(.1), gloss_black, -1.2, 1.5))
deep_at = lambda x, y, g: (x, y + UP, float(nose_z(x)) + g)
aim = V(.25, 0, .97)
proj1 = [tube('tool', [V(*deep_at(8.25, 10.05, -.65)), V(*deep_at(8.25, 10.05, -.25))], [.36, .34], gloss_black, sides=24),
         tube('tool', [V(*deep_at(8.25, 10.05, -.26)), V(*deep_at(8.25, 10.05, -.14))], [.28, .22], led_white, sides=24)]
proj2 = [tube('tool', [V(*deep_at(7.15, 9.85, -.65)), V(*deep_at(7.15, 9.85, -.25))], [.32, .30], gloss_black, sides=24),
         tube('tool', [V(*deep_at(7.15, 9.85, -.26)), V(*deep_at(7.15, 9.85, -.14))], [.24, .19], led_white, sides=24)]
drl_top = sheet(front_skin, up([(6.25, 10.62), (8.85, 10.66), (8.85, 10.80), (6.25, 10.76)]), 'z', 3, 12, led_white, -.22, .08)
panel('headlight_housing', recolor(bowl, gloss_black), *proj1, *proj2, drl_top, twin=True)
panel('marker_light', around([(spot(9.12), 9.86 + UP), (spot(z=5.25), 9.9 + UP)], [(spot(9.12), 10.5 + UP), (spot(z=5.25), 10.5 + UP)], amber, -.2, .15), twin=True)
panel('headlight', around(*eye_in(.02), lens, .01, .05), twin=True)

shut = [(4.59, 9.67), (3.96, 9.18), (3.38, 8.77), (3.04, 8.4)]
for s in (1, -1):
    cut(body, prism(ribbon(up(shut), .05), 'x', *sorted((s * 9, s * 12))))

deck = prism(round_off([(-6.7, 5.9), (6.7, 5.9), (5.9, 7.0), (4.3, 7.95), (-4.3, 7.95), (-5.9, 7.0)], .4), 'y', 11.02, 11.1, black)
cut(deck, prism(round_off([(-.75, 7.4), (.75, 7.4), (.75, 8.4), (-.75, 8.4)], .1), 'y', 10.5, 12.5, black))
panel('closeout_panel', deck)

# Fenders + body-color flares + 6'4" box split
nose = cut(m.add('tool', [v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons], paint, False), wall(-5.64, 12, 0, 20, 0, 12), 'INTERSECT')
arch = lambda z: prism(circle(z, TOP_ARCH, ARCH + .36, 72), 'x', 6, 12)


def lip(z):
    o = cut(cut(shell(lower, .10, .34, paint), arch(z), 'INTERSECT'), prism(circle(z, TOP_ARCH, ARCH - .02, 72), 'x', 6, 12))
    return recolor(cut(o, wall(-62, 12, 0, 5.2, 6, 12)), paint)


flare = cut(cut(shell(lower, .10, .34, paint), prism(inset(ARCH_F, -.55), 'x', 6, 12), 'INTERSECT'), prism(inset(ARCH_F, .02), 'x', 5, 13))
cut(flare, wall(0, 12, 0, 7.12, 6, 12))
cut(flare, wall(-12, 1, 0, 5.2, 6, 12))
panel('fender', recolor(nose, paint), recolor(flare, paint), twin=True)
box_ = cut(m.add('tool', [v.co.copy() for v in body.data.vertices], [tuple(f.vertices) for f in body.data.polygons], paint, False), wall(REAR - 5, -29.3, 0, 20, -12, 12), 'INTERSECT')
for a in body.data.materials[1:]:
    box_.data.materials.append(a)
cut(body, wall(-5.7, 13, 0, 25, -13, 13))
cut(body, wall(REAR - 5, -29.2, 0, 25, -13, 13))


under = m.material('underbody', (.05, .05, .052), 0, .85)


def underneath(o):
    o.data.materials.append(under)
    k = len(o.data.materials) - 1
    for p in o.data.polygons:
        x, y, z = p.center.x, p.center.z, -p.center.y
        if y < 8.6 and abs(x) < 8.95 and not (p.normal.y > .5 and z < BOX_END + .3 and y > 7):
            p.material_index = k
    return o


panel('body', underneath(body))
panel('cab', greenhouse)

# ---- cowl + wipers
COWL = [(-8.45, 13.3), (-7.4, 13.6), (-5, 13.88), (0, 14.0), (5, 13.88), (7.4, 13.6), (8.45, 13.3), (8.3, 13.8), (7.95, 14.38), (-7.95, 14.38), (-8.3, 13.8)]
PIVOTS = {'driver': (V(6.6, 13.62, -4.92), .78), 'passenger': (V(-1.0, 13.66, -4.92), 1.03)}
unit = lambda v: V(*v) / np.linalg.norm(v)
LEAN = unit((0, .66, .75))
cowl = sheet(cab, COWL, 'z', -7, 0, black, .07, .07)
for p, k in PIVOTS.values():
    cut(cowl, rod(p, p + LEAN * 1.6, .13, black, 24))
panel('cowl', cowl)

OFF = unit((0, .86, .5))
pane = BVHTree.FromPolygons([tuple(v.co) for v in parts['windshield'].data.vertices], [tuple(f.vertices) for f in parts['windshield'].data.polygons])


def on_glass(x, z, up_=0):
    return V(x, pane.ray_cast(Vector((x, -z, 30)), Vector((0, 0, -1)))[0].z, z) + OFF * up_


def strip(path, outline, mat):
    rings = []
    for i, q in enumerate(path):
        along = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        up_ = unit(OFF - along * along.dot(OFF))
        rings.append([tuple(q + np.cross(along, up_) * w + up_ * h) for w, h in outline])
    return loft('tool', rings, mat)


wiper_rubber = m.material('wiper_rubber', (.012, .012, .013), 0, .85)
for name, (xa, za), (xb, zb) in (('driver', (5.2, -5.1), (-.35, -5.2)), ('passenger', (-2.3, -5.1), (-7.55, -5.8))):
    pivot, seat_ = PIVOTS[name]
    foot = [on_glass(xa + (xb - xa) * k, za + (zb - za) * k) for k in np.linspace(0, 1, 23)]
    joint = foot[11] + OFF * .2
    along = unit(foot[14] - foot[8])
    across = unit(np.cross(OFF, along))
    blade = [strip(foot, [(-.009, .012), (.009, .012), (.014, .05), (.035, .06), (.035, .085), (-.035, .085), (-.035, .06), (-.014, .05)], wiper_rubber),
             strip(foot[:11], [(-.06, .085), (.06, .085), (.05, .115), (.0, .2), (-.03, .2), (-.05, .12)], black),
             strip(foot[12:], [(-.06, .085), (.06, .085), (.05, .115), (.0, .2), (-.03, .2), (-.05, .12)], black),
             strip([foot[11] + along * k for k in (-.46, -.42, .42, .46)], [(-.085, .07), (.085, .07), (.085, .15), (.06, .19), (-.06, .19), (-.085, .15)], black)]
    panel('wiper_blade_' + name, *blade)
    top = pivot + LEAN * seat_
    hinge_w = top + unit((-.66, .2, -.2)) * .78
    grip = joint - along * .02 + OFF * .055
    knee = grip - along * .95 + across * (.3 if across[2] > 0 else -.3) + OFF * .1
    reach = hinge_w + (knee - hinge_w) * .6 + OFF * .07
    panel('wiper_arm_' + name,
          tube('tool', [top - LEAN * .06, top + LEAN * .13], [.14, .14], black, sides=16, bend=False),
          tube('tool', [hinge_w - unit(reach - hinge_w) * .12 + OFF * .03, hinge_w + OFF * .05, reach], [.11, .12, .065], black, ry=[.06, .075, .045], sides=12),
          tube('tool', [reach, knee, grip + along * .1], [.05, .045, .045], black, ry=[.025, .025, .025], sides=10))

# ---- 6'4" box, capless fuel door, Multi-Function Tailgate, tri-fold tonneau cover, spray-in bedliner
fuel = round_off([(-30.7, 9.8), (-30.7, 11.5), (-32.85, 11.5), (-32.85, 9.8)], .55)
door_f = sheet(lower, inset(fuel, .05), 'x', 6, 12, paint, 0, .2)
cut(box_, prism(fuel, 'x', 9.3, 12))
way = lambda mat: tube('tool', [(9.55, 11.05, -31.87), (9.13, 10.35, -31.7), (8.88, 9.4, -31.2), (8.7, 8.2, -30.72), (8.6, 7.7, -30.72)], .4, mat, sides=24)
cut(box_, way(paint))
panel('fuel_door', door_f, cut(box((8.9, 9.7, -33), (9.5, 11.6, -30.55), paint), way(paint)))

GATE = [(-8.05, 7.95), (8.05, 7.95), (8.05, 16), (-8.05, 16)]
gate = cut(m.add('tool', [v.co.copy() for v in box_.data.vertices], [tuple(f.vertices) for f in box_.data.polygons], paint, False), prism(inset(GATE, .05), 'z', BOX_END - 2, BOX_END + .62), 'INTERSECT')
cut(box_, prism(GATE, 'z', BOX_END - 2, BOX_END + .64))
cut(box_, wall(REAR - 1, REAR + 4.06, 3, 7.76, -12, 12))
cut(box_, wall(BOX_END - 2, BOX_END + 1.1, 7, 8.1, -8.05, 8.05))
cut(gate, wall(BOX_END - 2, BOX_END + 1, 14.1, 16, -9, 9))
HANDLE = round_off([(-1.2, 12.36), (1.2, 12.36), (1.56, 13.5), (-1.56, 13.5)], .15)
cut(gate, prism(HANDLE, 'z', BOX_END - 1, BOX_END + .25))
DIP = lambda x: 10.15 - .42 * soft((3.95 - abs(x)) / 1.4)


def gate_in(x, y):
    return .13 * soft((DIP(x) - y) / .4) - .07 * soft((8.85 - y) / .35) + .05 * math.exp(-((y - 13.25) / .3) ** 2) + .16 * max(0, (y - 13.92) / .18) ** 2 + .12 * max(0, (8.12 - y) / .17) ** 2


XS, YS = np.linspace(-8, 8, 81), np.r_[np.linspace(8, 8.2, 5), np.linspace(8.3, 13.8, 56), np.linspace(13.88, 14.1, 6)]
k_g = len(YS)
face_ = [at(x, y, BOX_END + gate_in(x, y)) for x in XS for y in YS]
back_ = [at(x, y, BOX_END + .3) for x in XS for y in YS]
quads = [(i * k_g + j, i * k_g + j + 1, (i + 1) * k_g + j + 1, (i + 1) * k_g + j) for i in range(len(XS) - 1) for j in range(k_g - 1)]
edge_ = [j for j in range(k_g)] + [i * k_g + k_g - 1 for i in range(1, len(XS))] + [(len(XS) - 1) * k_g + j for j in range(k_g - 2, -1, -1)] + [i * k_g for i in range(len(XS) - 2, 0, -1)]
N_g = len(face_)
outer = m.add('tool', face_ + back_, quads + [tuple(N_g + q for q in f[::-1]) for f in quads] + [(a, b, N_g + b, N_g + a) for a, b in zip(edge_, edge_[1:] + edge_[:1])], paint)
cut(gate, wall(BOX_END - 2, BOX_END + .29, 7, 16, -9, 9))
cut(outer, prism(HANDLE, 'z', BOX_END - 1, BOX_END + .25))
# Multi-Function Tailgate 60/40 split seam bar
mft_seam = box((-1.63, 8.05, BOX_END - .02), (-1.55, 13.95, BOX_END + .25), dark)
panel('tailgate', recolor(gate, paint), outer, mft_seam, prism([(BOX_END - .02, 13.85), (BOX_END + .62, 13.85), (BOX_END + .62, 14.17), (BOX_END - .02, 14.15)], 'x', -8, 8, black))

bezel = prism(inset(HANDLE, .03), 'z', BOX_END - .02, BOX_END + .22, paint)
pocket = round_off([(-.86, 12.5), (.86, 12.5), (.97, 12.86), (-.97, 12.86)], .1)
cut(bezel, prism(pocket, 'z', BOX_END - .2, BOX_END + .15, black))
panel('tailgate_handle', bezel, prism([(BOX_END + .1, 12.95), (BOX_END - .05, 12.95), (BOX_END - .08, 13.14), (BOX_END - .11, 13.18), (BOX_END - .11, 13.27), (BOX_END - .05, 13.35), (BOX_END + .1, 13.35)], 'x', -1.08, 1.08, gloss_black),
      rod((0, 13.06, BOX_END + .05), (0, 13.06, BOX_END - .1), .1, plug_black, 20))

# Night Edition black rear badges: RAM + LIMITED (clear of tailgate crease)
panel('badge_tailgate',
      word('RAM', lambda u, v: (-u, 11.1 + v), .62, .45, .11, 'z', BOX_END - .16, BOX_END + .06, .22, gloss_black),
      word('LIMITED', lambda u, v: (5.2 - u, 9.25 + v), .26, .24, .055, 'z', BOX_END - .16, BOX_END + .06, .20, gloss_black))

panel('box', underneath(box_))
panel('box_lip', lip(-BASE), twin=True)

liner_black = m.material('bedliner', (.02, .02, .021), 0, .95)


def bed(k, y0, y1, end):
    o = prism([(-8.4 + k, end), (8.4 - k, end), (8.4 - k, -30.1 - k), (-8.4 + k, -30.1 - k)], 'y', y0, y1, liner_black)
    for s in (1, -1):
        cut(o, prism(circle(-BASE, TOP_ARCH, 5.65 + k), 'x', *sorted((s * (6.45 - k), s * 9)), liner_black))
    return o


panel('bedliner', recolor(cut(bed(.005, 8.605, 13.88, BOX_END + .74), bed(.07, 8.67, 16, BOX_END - 1)), liner_black),
      *[box((x - .22, 8.62, BOX_END + .8), (x + .22, 8.77, -30.2), liner_black) for x in np.arange(-6, 6.1, 1)])
rail = round_off([(BOX_END + .3, 13.9), (-29.6, 13.8), (-29.6, 14.12), (BOX_END + .3, 14.24)], .1)
panel('box_rail_cap', prism(rail, 'x', 8.29, 9.25, black), twin=True)

# Tri-Fold Tonneau Cover spanning the 6'4" bed
t_z0, t_z1 = BOX_END + .45, -29.8
t_len = t_z1 - t_z0
t_panels = [box((-8.55, 14.12, t_z0 + i * t_len / 3 + .06), (8.55, 14.34, t_z0 + (i + 1) * t_len / 3 - .06), black) for i in range(3)]
t_seams = [box((-8.52, 14.10, t_z0 + i * t_len / 3 - .06), (8.52, 14.31, t_z0 + i * t_len / 3 + .06), dark) for i in (1, 2)]
panel('tonneau_cover', *t_panels, *t_seams)

# Night Edition LED Taillamps (black bezels)
E = BOX_END
TAIL = round_off([(E - .5, 13.1), (E + .95, 13.05), (E + 1.45, 12.2), (E + 2.0, 9.6), (E + 1.9, 9.45), (E - .5, 9.42)], .2)
STOP = round_off([(E - .5, 12.72), (E + .7, 12.7), (E + 1.08, 12.1), (E + 1.2, 11.68), (E - .5, 11.68)], .12)
WINDOWS = [round_off([(E - .5, 11.46), (E + 1.3, 11.46), (E + 1.42, 10.84), (E - .5, 10.84)], .1),
           round_off([(E - .5, 10.72), (E + 1.46, 10.72), (E + 1.62, 9.78), (E - .5, 9.78)], .1)]
deep_red = m.material('lens_deep_red', (.22, .004, .006), 0, .12)
for s in (1, -1):
    cut(box_, prism(inset(TAIL, -.05), 'x', *sorted((s * 8.09, s * 12))))
LAMP_BACK = inset(TAIL, .035)
housing_t = [outside(sheet(lower, LAMP_BACK, 'x', 5, 12, gloss_black, -.42, .1), 8.44),
             outside(cut(sheet(lower, LAMP_BACK, 'x', 5, 12, gloss_black, -.1, .36), prism(inset(LAMP_BACK, .07), 'x', 5, 13)), 8.42)]
lamp_t = outside(sheet(lower, TAIL, 'x', 5, 12, red, .06, .2), 8.12)
for w_t in WINDOWS + [inset(STOP, .05)]:
    cut(lamp_t, prism(w_t, 'x', 5, 12))
panel('taillight', *housing_t, lamp_t, outside(sheet(lower, inset(STOP, .06), 'x', 5, 12, deep_red, .03, .1), 8.14),
      *[outside(sheet(lower, inset(w_t, .03), 'x', 5, 12, lens, .035, .05), 8.16) for w_t in WINDOWS], twin=True)

# ---- Night Edition Body-Color Front & Rear Bumpers + Deployable Center Bed Step
def bumper(mat, z_end, y0, y1, depth, half, wrap, sign, bow=.9, corner=1.1, lean=0):
    def outline(inset_):
        w, out = half - inset_, []
        edge = lambda x: bow * (abs(x) / half) ** 2.5 + inset_
        xs = np.linspace(0, w - corner, 16)
        out += [(x, edge(x)) for x in xs]
        z0 = edge(w - corner)
        out += [(w - corner + corner * math.sin(a), z0 + corner * (1 - math.cos(a))) for a in np.linspace(.15, math.pi / 2, 8)]
        out += [(w, z) for z in np.linspace(z0 + corner, bow + wrap, 5)[1:]]
        return out
    rings, e = [], min(.22, (y1 - y0) * .35)
    for y, k in ((y0, e), (y0 + e * .3, e * .3), (y0 + e, 0), ((y0 + y1) / 2, -.05), (y1 - e, 0), (y1 - e * .3, e * .3), (y1, e)):
        k += lean * max(0, 1 - (y - y0) / (.45 * (y1 - y0)))
        o, i = outline(k), outline(depth)
        full = o + i[::-1] + [(-x, z) for x, z in i][1:] + [(-x, z) for x, z in o[::-1]][:-1]
        rings.append([(x, y, z_end - sign * z) for x, z in full])
    return loft('tool', rings, mat)


BAR, BAR_N, BAR_S = plan([(10.12, 3.9), (10.05, 4.4), (9.88, 5.5), (9.6, 6.53), (9.06, 7.37), (7.76, 8.21), (6.3, 9.05), (5.34, 9.47), (4.3, 9.68), (3.04, 9.89), (0, 9.99)], .7)
FACE = [(0, .5), (.02, .32), (.07, .17), (.16, .1), (.3, .1), (.5, .13), (.6, .13), (.67, .04), (.74, 0), (.9, 0), (.96, .05), (.99, .15), (1, .3), (1.0, 1.2)]
BAR_TOP = up([(0, 7.24), (3.99, 7.28), (5.24, 7.27), (5.6, 7.17), (5.95, 7.03), (6.4, 6.97), (7.47, 6.98), (8.48, 6.88), (9.6, 6.82), (10.2, 6.85)])
BAR_LOW = up([(0, 4.2), (3.5, 4.17), (3.83, 4.1), (4.16, 3.96), (4.5, 3.85), (4.85, 3.81), (6.29, 3.78), (6.74, 3.76), (6.95, 3.83), (7.14, 3.93), (7.77, 4.05), (8.64, 3.9), (9.3, 3.9), (9.65, 4.0), (10.2, 4.0)])


def bar(g, t, mat):
    rings = []
    for s in np.r_[np.linspace(0, BAR_S[-1], 70), np.linspace(BAR_S[-1], 0, 70)[1:]]:
        i, way = min(int(np.searchsorted(BAR_S, s)), len(BAR_S) - 1), 1 if len(rings) < 70 else -1
        (x, z), (nx, nz) = BAR[i], BAR_N[i]
        y0, y1 = curve(x, BAR_LOW), curve(x, BAR_TOP)
        pts = [(q - g, y0 + (y1 - y0) * v) for v, q in FACE]
        back = [(q - g + t, y0 + (y1 - y0) * (.05 + .9 * v)) for v, q in FACE[:-1]] + [(1.2 - g, y1 - .1)]
        rings.append([(way * (x - nx * q), y, z - nz * q) for q, y in pts + back[::-1]])
    return loft('tool', rings, mat)


INTAKE = round_off(mirror(up([(0, 6.38), (2.21, 6.34), (4.66, 6.35), (5.11, 6.24), (5.33, 6.12), (5.39, 5.95), (5.4, 5.69), (5.33, 5.41), (5.22, 5.34), (2.2, 5.34), (0, 5.39)])), .1)
FOG = round_off(up([(9.36, 6.23), (8.75, 6.12), (7.72, 6.25), (7.38, 6.24), (7.2, 6.14), (7.08, 5.92), (7.06, 5.65), (7.15, 5.42), (7.34, 5.24), (7.67, 5.21), (8.39, 5.13), (9.02, 5.12), (9.26, 5.23), (9.32, 5.73)]), .12)
HOOK = round_off(up([(6.43, 4.47), (6.36, 4.67), (6.21, 4.79), (5.92, 4.93), (5.58, 5.03), (5.08, 5.01), (4.5, 4.98), (4.27, 4.88), (4.18, 4.66), (4.22, 4.44), (4.38, 4.25), (4.61, 4.15), (4.91, 4.06), (5.33, 4.03), (5.93, 4.04), (6.18, 4.08), (6.34, 4.22)]), .12)
ways = lambda P: [[(s * x, y) for x, y in P] for s in (1, -1)]
o_fb = bar(0, .22, paint)
for q in [INTAKE] + ways(FOG) + ways(HOOK):
    cut(o_fb, prism(q, 'z', 5, 12, paint))
for s in (1, -1):
    cut(o_fb, prism(inset(ARCH_F, -.06), 'x', *sorted((s * 6, s * 12)), paint))
panel('bumper_front', recolor(o_fb, paint))
panel('bumper_front_inlet', cut(bar(-.45, .1, dark), prism(inset(INTAKE, -.05), 'z', 5, 12, dark), 'INTERSECT'))
c_fog, d_fog = V(8.1, 5.7 + UP, 7.45), V(.12, 0, .99)
panel('fog_light', tube('tool', [c_fog - d_fog * .1, c_fog + d_fog * .24], [.36, .34], gloss_black, sides=24, bend=False),
      tube('tool', [c_fog + d_fog * .24, c_fog + d_fog * .34], [.26, .20], led_white, sides=24, bend=False), twin=True)

# Active front air dam
rings_d, line_d = [], [(4.35, .5), (3.6, .85), (3.2, 1.25), (2.92, 2.1), (2.45, 2.25), (2.4, 2.35), (2.45, 2.45), (2.95, 2.3), (3.25, 1.45), (3.65, 1.05), (4.35, .7)]
for s in np.r_[np.linspace(0, BAR_S[-1], 50), np.linspace(BAR_S[-1], 0, 50)[1:]]:
    i, way = min(int(np.searchsorted(BAR_S, s)), len(BAR_S) - 1), 1 if len(rings_d) < 50 else -1
    x, z = BAR[i]
    z = max(z, 5.27)
    rings_d.append([(way * x * (1 - .015 * q - .02), y, 5.27 + (z - 5.27) * (1 - q / 4.75)) for y, q in line_d])
panel('air_dam', loft('tool', rings_d, black))

# Body-color rear bumper with dual exhaust cutouts + step pads + deployable center bed step
PIPES = (5.72, 7.28)
TOP_EDGE = [(0, 5.5), (2.8, 5.5), (2.95, 5.56), (3.35, 6.36), (3.55, 6.5), (3.9, 6.54), (7.7, 6.62), (8.15, 6.72), (8.5, 7.02), (8.8, 7.5), (9.0, 7.66), (9.2, 7.72)]
LOW_EDGE = [(0, 5.0), (3.2, 5.0), (3.5, 5.08), (3.95, 5.44), (4.2, 5.5), (9.2, 5.5)]
WIDE, BOW = 9.75, .4
around_ = lambda pts: [(-x, y) for x, y in pts[::-1]] + [p for p in pts if p[0] > 0]
o_rb = bumper(paint, REAR, 5.0, 7.72, .3, WIDE, 3.2, -1, BOW, .8)
cut(o_rb, prism(around_(TOP_EDGE) + [(9.2, 9), (-9.2, 9)], 'z', REAR - 2, REAR + 5.2, paint))
cut(o_rb, prism([(-12, 4), (12, 4), (12, 5.5)] + around_(LOW_EDGE)[::-1] + [(-12, 5.5)], 'z', REAR - 2, REAR + 5.2, paint))
low_rb = bumper(black, REAR + .1, 4.92, 5.52, .8, WIDE - .12, 3.1, -1, BOW, .8)
cut(low_rb, wall(REAR - 2, REAR + 5.2, 4, 6, -3.75, 3.75, black))
for s in (-1, 1):
    a, b = (s * x for x in PIPES)
    cut(low_rb, prism(round_off([(a, 4), (b, 4), (b - s * .12, 5.6), (a + s * .12, 5.6)], .05), 'z', REAR - 2, REAR + 5.2, black))
steps_rb = prism([(x, y - .12) for x, y in around_([p for p in TOP_EDGE if p[0] < 8.6])] + [(8.6, 5.8), (3.6, 5.8), (3.3, 5.15), (-3.3, 5.15), (-3.6, 5.8), (-8.6, 5.8)], 'z', REAR + .3, REAR + 1.7, black)
cut(steps_rb, prism([(-2.6, 4.9), (2.6, 4.9), (2.6, 5.25), (-2.6, 5.25)], 'z', REAR + .2, REAR + 1.5, black))
panel('bumper_rear', recolor(o_rb, paint), recolor(low_rb, black), steps_rb)

# Mopar Deployable Center Bed Step under rear bumper
panel('bed_step',
      box((-1.3, 4.15, REAR + .35), (1.3, 4.55, REAR + 1.45), black),
      box((-1.0, 4.55, REAR + 1.25), (1.0, 5.2, REAR + 1.75), frame_black))

# ---- Night Edition badges, body-color handles, Black Power-Fold Trailer-Tow Mirrors, Power Running Boards, CHMSL, Liners
def lettered(name, make, joined=False):
    o = one(name, *make(1))
    right = both(o)[1]
    bpy.data.objects.remove(o)
    if joined:
        return panel(name, *make(-1), right)
    parts[name + '_r'] = right
    panel(name, *make(-1))


def hood_badge_ho(way):
    at_ = lambda a, b: (.5 - a, 12.5 + .04 * a + b)
    edge = round_off([at_(*q) for q in ((0, .52), (0, .36), (.22, .02), (2.64, 0), (2.9, .1), (2.86, .24), (2.56, .7), (2.32, .78), (.26, .8))], .1)
    line = lambda text, off, b, w, h, stroke, mat, g, t, gap: badge(text, lower, lambda u, v: at_(1.52 - way * (off + u), b + v), w, h, stroke, 'x', 5, 12, mat, g, t, gap)
    plate = lay(recolor(prism(edge, 'x', 5, 12, gloss_black), gloss_black), lower, 'x', 5, 12, .10, .15, .15)
    return [plate, line('1500', .05 * way, .48, .41, .31, .08, chrome, .14, .10, .15), line('HO', 0, .14, .22, .16, .04, red, .14, .08, .22)]


lettered('badge_hood', hood_badge_ho, joined=True)
lettered('badge_door', lambda way: [badge('RAM', lower, lambda u, v: (-8.1 + way * u, 7.62 + v), .62, .44, .12, 'x', 5, 12, gloss_black, .08, .16, .2)])

for name, z in (('handle_front', -14.9), ('handle_rear', -25.2)):
    w = curve(z, HALF) - .13
    pocket = round_off([(z - 1.3, 11.65), (z + 1.3, 11.6), (z + 1.3, 12.3), (z - 1.3, 12.42)], .28)
    for q in ('door_front' if 'front' in name else 'door_rear', ('door_front' if 'front' in name else 'door_rear') + '_r'):
        k_s = -1 if q.endswith('_r') else 1
        cut(parts[q], prism(inset(pocket, .12), 'x', *sorted((k_s * (w - .3), k_s * 12))))
    panel(name + '_cup', sheet(lower, pocket, 'x', 9, 12, paint, -.2, .08), twin=True)
    panel(name, tube('tool', [(w - .28, 12.02, z + 1.12), (w + .02, 12.0, z + .95), (w + .1, 12.0, z), (w + .02, 12.02, z - .85), (w - .28, 12.02, z - 1.08)], .1, paint, ry=.19, sides=14), twin=True)

# Sculpted Black Power-Fold Power-Telescoping Trailer-Tow Mirrors (lofted aerodynamic housing + dual telescoping arms + amber signal)
tow_arms = [
    tube('tool', [(9.12, 14.12, -7.25), (9.85, 14.18, -7.55), (10.75, 14.22, -7.85)], [.22, .18, .16], gloss_black, ry=[.16, .13, .12], sides=16),
    tube('tool', [(9.05, 15.02, -7.25), (9.85, 15.08, -7.55), (10.75, 15.10, -7.85)], [.20, .16, .15], gloss_black, ry=[.14, .12, .11], sides=16),
]
tow_profile = round_off([(10.65, 13.78), (12.88, 13.72), (13.05, 15.88), (10.72, 15.96)], .34, 6)
tow_head = loft('tool', [
    [(x, y, -8.86) for x, y in tow_profile],
    [(x, y, -8.70) for x, y in tow_profile],
    [(10.68 + (x - 10.68) * .96, 14.85 + (y - 14.85) * .95, -7.95) for x, y in tow_profile],
    [(10.78 + (x - 10.78) * .82, 14.85 + (y - 14.85) * .84, -7.42) for x, y in tow_profile],
    [(11.15 + (x - 11.15) * .55, 14.85 + (y - 14.85) * .58, -7.15) for x, y in tow_profile],
], gloss_black)
tow_signal = loft('tool', [
    [(x, y, -7.55) for x, y in round_off([(12.55, 14.48), (12.92, 14.48), (12.92, 14.72), (12.55, 14.72)], .06, 3)],
    [(x, y, -7.28) for x, y in round_off([(12.40, 14.52), (12.76, 14.52), (12.76, 14.68), (12.40, 14.68)], .05, 3)],
], amber)
tow_base = prism(round_off([(-7.75, 13.15), (-6.72, 13.15), (-6.72, 14.15), (-7.65, 15.25)], .22), 'x', 8.95, 9.48, gloss_black)
panel('mirror', *tow_arms, tow_head, tow_signal, tow_base, twin=True)
panel('mirror_glass',
      prism(round_off([(10.82, 14.56), (12.82, 14.54), (12.88, 15.78), (10.86, 15.82)], .18), 'z', -8.90, -8.82, chrome),
      prism(round_off([(10.82, 13.92), (12.78, 13.90), (12.82, 14.44), (10.84, 14.46)], .14), 'z', -8.90, -8.82, chrome), twin=True)

panel('antenna', loft('tool', [[(w * math.cos(a), y, zc + d * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for w, d, y, zc in ((.34, 1.0, 19.1, -25.3), (.3, .95, 19.3, -25.35), (.16, .7, 19.5, -25.55), (.05, .3, 19.75, -25.95))], paint))
lamp_ = lambda x0, x1, y0, y1, r, mat, g, t: sheet(cab, round_off([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r), 'z', -31, -26, mat, g, t)
panel('stop_light', lamp_(-2.2, 2.2, 17.98, 18.62, .22, gloss_black, .06, .15), lamp_(-1.03, 1.03, 18.06, 18.54, .06, red, .1, .08),
      *[lamp_(*sorted((s * 1.06, s * 2.0)), 18.06, 18.54, .14, led_white, .08, .05) for s in (1, -1)])
panel('rocker', sheet(lower, [(-6.4, 3.5), (-28.9, 3.5), (-28.9, 4.35), (-6.4, 4.35)], 'x', 8, 12, black, .04, .2), twin=True)

# Power Deployable Running Boards (stowed tucked under rockers; `fitted.js` can deploy them!)
rb_bar = box((8.25, 3.25, -27.8), (9.45, 3.62, -6.9), black)
rb_arms = [box((6.5, 3.45, z - .2), (8.6, 3.85, z + .2), frame_black) for z in (-8.8, -25.8)]
panel('running_board', rb_bar, *rb_arms, twin=True)

liner_w = lambda z, x, out: recolor(sweep([(ARCH - .08, x), (ARCH - .08, out), (ARCH + .02, out), (ARCH + .02, x)], TOP_ARCH, z, -8, 188, black, 36), black)
panel('splash_shield_front', liner_w(0, 6.2, 9.5), twin=True)
panel('splash_shield_rear', liner_w(-BASE, 6.5, 9.45), twin=True)

# ---- 22 x 9.0 in Premium Black Night Edition Wheels + 285/45R22XL Falken AT Tires
tire_rubber = m.material('tire', (.02, .02, .02), 0, .9)
wheels = []


def wheel(end, x, z):
    R = RIM + .10
    spin = lambda name, prof, mat, k=96: m.add(name, [at(x + u, TIRE + q * math.sin(a), z + q * math.cos(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False) for q, u in prof],
                                               [(i * len(prof) + j, i * len(prof) + (j + 1) % len(prof), (i + 1) % k * len(prof) + (j + 1) % len(prof), (i + 1) % k * len(prof) + j) for i in range(k) for j in range(len(prof))], mat, False)
    disc = spin('tool', [(.45, -.28), (.60, -.28), (1.02, -.38), (1.28, -.28), (2.25, -.12), (R - .16, -.09), (R - .05, -.05), (R, .02), (R, -.48), (R - .2, -.72), (2.15, -.78), (1.0, -.92), (.45, -.92)], gloss_black)
    turn = lambda a, pts: [(z + p * math.cos(a) - q * math.sin(a), TIRE + p * math.sin(a) + q * math.cos(a)) for p, q in pts]
    for i in range(6):
        a = math.radians(60 * i + 120)
        cut(disc, prism(round_off(turn(a, [(1.18, -.18), (1.18, .18), (1.85, .66), (2.42, .76), (2.62, .42), (2.62, -.42), (2.42, -.76), (1.85, -.66)]), .28), 'x', x - 2, x + 1, gloss_black))
    nuts = []
    for i in range(6):
        a = math.radians(60 * i + 90)
        p = V(x, TIRE + .6985 * math.sin(a), z + .6985 * math.cos(a))
        nuts += [tube('tool', [p + V(-.5, 0, 0), p + V(-.36, 0, 0)], .16, gloss_black, sides=18),
                 tube('tool', [p + V(-.4, 0, 0), p + V(-.16, 0, 0), p + V(-.12, 0, 0)], [.125, .125, .09], gloss_black, sides=6, bend=False)]
    wheels.extend(both(one('rim_' + end, disc)))
    wheels.extend(both(one('lug_nuts_' + end, nuts)))
    wheels.extend(both(one('barrel_' + end, lathe([(R - .02, x - .3), (R - .02, x - TIRE_W), (R + .06, x - TIRE_W), (R + .06, x - TIRE_W + .1), (R - .1, x - TIRE_W + .1), (R - .12, x - .3)], TIRE, z, gloss_black))))
    wheels.extend(both(one('cap_' + end, spin('tool', [(.01, -.16), (.38, -.17), (.42, -.21), (.50, -.21), (.54, -.27), (.54, -.5), (.01, -.5)], gloss_black, 48))))
    R_t, w, k_t = RIM + .08, TIRE_W, 180
    prof = [(R_t, -.08, 0), (R_t + .12, .0, 0), (R_t + .2, .0, 0), (R_t + .22, .03, 0), (TIRE - .75, .06, 0), (TIRE - .48, .02, 0), (TIRE - .26, -.05, 1), (TIRE - .08, -.18, 1), (TIRE - .02, -.38, 1), (TIRE, -.56, 1)]
    for g_t in (-.80, -1.20, -w + 1.20, -w + .80):
        prof += [(TIRE, g_t + .06, 0), (TIRE - .10, g_t + .04, 0), (TIRE - .10, g_t - .04, 0), (TIRE, g_t - .06, 0)]
    prof += [(TIRE, -w + .56, 1), (TIRE - .02, -w + .38, 1), (TIRE - .08, -w + .18, 1), (TIRE - .26, -w + .05, 1), (TIRE - .68, -w - .05, 0), (R_t, -w + .08, 0)]
    n_p = len(prof)
    P_t = [at(x + u, TIRE + (q - (.09 if c and i % 4 == 0 else 0)) * math.sin(2 * math.pi * i / k_t), z + (q - (.09 if c and i % 4 == 0 else 0)) * math.cos(2 * math.pi * i / k_t)) for i in range(k_t) for q, u, c in prof]
    wheels.extend(both(m.add('tire_' + end, P_t, [(i * n_p + j, i * n_p + (j + 1) % n_p, (i + 1) % k_t * n_p + (j + 1) % n_p, (i + 1) % k_t * n_p + j) for i in range(k_t) for j in range(n_p)], tire_rubber)))


for end, z, track in (('front', 0, TRACK[0]), ('rear', -BASE, TRACK[1])):
    wheel(end, track / 2 + TIRE_W / 2, z)

os.makedirs(OUT, exist_ok=True)
finish(os.path.join(OUT, 'body.glb'), list(parts.values()))
finish(os.path.join(OUT, 'wheels.glb'), wheels)

if '--pictures' in sys.argv:
    m.picture(os.path.join(OUT, 'front34.png'), eye=(32, 16, 28), look=(0, 8, -20))
    m.picture(os.path.join(OUT, 'rear34.png'), eye=(-34, 17, -72), look=(0, 8, -24))
    m.picture(os.path.join(OUT, 'side.png'), eye=(68, 10, -21), look=(0, 9.5, -21))
