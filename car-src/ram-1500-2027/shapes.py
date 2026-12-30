"""Shared dimensions, materials and geometry helpers for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4 (3.0L Hurricane HO)."""
import json
import math
import os
import struct
import sys

sys.path.insert(0, 'car-src/tools')
import model as m  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402

at = m.at

# Published dimensions for 2027 Ram 1500 Limited Crew Cab 6'4" Box 4x4 (app units: 1 = 10 cm)
# Length: 241.8 in (614.2 cm), Wheelbase: 153.5 in (389.9 cm), Width w/o mirrors: 82.1 in (208.5 cm), Height: 77.5 in (196.9 cm)
LENGTH, BASE = 61.42, 38.99
DZ = -(BASE - 36.70)                                         # -2.29 rearward stretch from 5'7" box (144.5 in -> 153.5 in WB)
RIM = 22 * 2.54 / 20                                         # 22 x 9.0 in Night Edition wheels (2.794)
TIRE_W = 2.85                                                # 285/45R22XL Falken BSW All-Terrain
TIRE = RIM + TIRE_W * .45                                    # 4.0765 (40.77 cm radius)
TRACK = (17.40, 17.30)                                       # 68.5 in front, 68.1 in rear
HUB = [t / 2 + TIRE_W / 2 - .95 for t in TRACK]

# Materials: Serrano-Green Metallic + Night Edition gloss black accents + Limited Black/Ebony Red interior
paint = m.material('paint_serrano_green', (.018, .085, .036), .55, .20)
gloss_black = m.material('night_black', (.015, .015, .018), .40, .16)
black = m.material('trim', (.022, .022, .024), 0, .62)
dark = m.material('gap', (.012, .012, .012), 0, .95)
ebony_leather = m.material('ebony_leather', (.032, .028, .03), 0, .55)
ebony_red = m.material('ebony_red', (.22, .028, .032), 0, .52)


def clear(name, color, alpha, rough=.05):
    mat = m.material(name, color, 0, rough)
    mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = alpha
    mat.surface_render_method = 'BLENDED'
    return mat


glass = clear('glass', (.03, .04, .045), .42)
privacy = clear('glass_dark', (.012, .015, .016), .80)
lens = clear('lens', (.82, .86, .90), .07)
chrome = m.material('chrome', (.72, .73, .75), .95, .15)
lamp = m.material('reflector', (.82, .84, .86), .98, .06)
led_white = m.material('led_white', (.92, .95, 1.0), .2, .1)
red = m.material('lamp_red', (.48, .01, .015), .1, .18)
amber = m.material('lamp_amber', (.85, .3, .02), .1, .25)
blue = m.material('marks_blue', (.05, .3, .75), 0, .4)
steel = m.material('steel', (.32, .33, .35), .8, .45)
cast = m.material('cast', (.52, .53, .55), .7, .48)
aluminum = m.material('aluminum', (.65, .67, .70), .85, .32)
frame_black = m.material('frame_black', (.045, .045, .05), .3, .55)
skid_steel = m.material('skid_steel', (.16, .17, .18), .65, .52)
rubber = m.material('rubber', (.03, .03, .03), 0, .85)
air_bag_rubber = m.material('air_bag_rubber', (.038, .04, .044), .05, .72)
rust = m.material('exhaust', (.32, .24, .18), .55, .58)
zinc = m.material('zinc', (.6, .6, .56), .85, .35)
plug_black = m.material('plug', (.035, .035, .038), 0, .5)
plug_grey = m.material('plug_lock', (.3, .31, .33), 0, .5)
coolant_purple = m.material('oat_coolant', (.48, .12, .42), 0, .35)
yellow_cap = m.material('cap_yellow', (.85, .68, .05), 0, .4)
blue_cap = m.material('cap_blue', (.06, .28, .75), 0, .4)
red_cap = m.material('cap_red', (.72, .05, .05), 0, .4)
filter_paper = m.material('filter_paper', (.82, .78, .66), 0, .85)
copper = m.material('copper', (.72, .36, .18), .85, .35)


def loft(name, rings, mat):
    n = len(rings[0])
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    faces += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return m.add(name, [at(*p) for r in rings for p in r], faces, mat)


def prism(points, axis, lo, hi, mat=dark):
    put_ = {'x': lambda a, b, c: (c, b, a), 'y': lambda a, b, c: (a, c, b), 'z': lambda a, b, c: (a, b, c)}[axis]
    return loft('tool', [[put_(a, b, c) for a, b in points] for c in (lo, hi)], mat)


def round_off(points, r, steps=5):
    out, P = [], [np.array(p, float) for p in points]
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        k = min(r, la * .45, lb * .45)
        s, e = p + a / la * k, p + b / lb * k
        out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e) for t in np.linspace(0, 1, steps)]
    return out


def circle(a, b, r, n=48):
    return [(a + r * math.cos(2 * math.pi * i / n), b + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ribbon(line, w=.07):
    P = [np.array(p, float) for p in line]
    left, right = [], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w / 2
        left.append(tuple(p + n))
        right.append(tuple(p - n))
    return left + right[::-1]


def cut(o, tool, how='DIFFERENCE', first=None):
    before = o.data.copy()
    first = first or ('EXACT' if how == 'DIFFERENCE' else 'MANIFOLD')
    for solver in (first, 'MANIFOLD' if first == 'EXACT' else 'EXACT'):
        mod = o.modifiers.new('cut', 'BOOLEAN')
        mod.object, mod.operation, mod.solver, mod.material_mode = tool, how, solver, 'TRANSFER'
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier='cut')
        if len(o.data.polygons):
            break
        o.data = before.copy()
    else:
        raise ValueError(f'nothing is left of {o.name}')
    bpy.data.objects.remove(tool)
    return o


def fuse(*pieces):
    o = pieces[0]
    for p in pieces[1:]:
        cut(o, p, 'UNION')
    return o


def both(o):
    twin = o.copy()
    twin.data, twin.name = o.data.copy(), o.name + '_r'
    bpy.context.scene.collection.objects.link(twin)
    for v in twin.data.vertices:
        v.co.x = -v.co.x
    twin.data.flip_normals()
    return o, twin


LETTERS = {
    'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(.1, .5), (.9, .5)]],
    'E': [[(1, 1), (0, 1), (0, 0), (1, 0)], [(.1, .5), (.85, .5)]],
    'I': [[(.5, 0), (.5, 1)]],
    'T': [[(0, 1), (1, 1)], [(.5, .9), (.5, 0)]],
    'M': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(.1, .88), (.5, .3), (.9, .88)]],
    'A': [[(0, 0), (.38, 1), (.62, 1), (1, 0)], [(.22, .3), (.78, .3)]],
    'R': [[(0, 0), (0, 1)], [(.1, 1), (1, 1, 1), (1, .38, 1), (.1, .38)], [(.55, .3), (.92, 0)]],
    'L': [[(0, 1), (0, 0), (1, 0)]],
    'D': [[(0, 0), (0, 1)], [(.1, 1), (.85, 1, 1), (1, .5), (.85, 0, 1), (.1, 0)]],
    'U': [[(0, 1), (0, 0, 1), (1, 0, 1), (1, 1)]],
    'O': ['loop'],
    'C': [[(1, .85), (.85, 1, 1), (.15, 1, 1), (0, .85), (0, .15), (.15, 0, 1), (.85, 0, 1), (1, .15)]],
    'N': [[(0, 0), (0, 1)], [(0, 1), (1, 0)], [(1, 0), (1, 1)]],
    '1': [[(.1, 1), (.6, 1), (.6, 0)]],
    '3': [[(0, 1), (1, 1, 1), (1, .52, 1), (.2, .52)], [(1, .52, 1), (1, 0, 1), (0, 0)]],
    '5': [[(1, 1), (0, 1), (0, .56), (1, .56, 1), (1, 0, 1), (0, 0)]],
    '0': ['loop'],
}


def stroke_sides(P, s, r, soft, closed=False):
    P, n, sides = [np.array(p, float) for p in P], len(P), []
    unit = lambda v: v / np.linalg.norm(v)
    if not closed:
        P[0], P[-1] = P[0] - unit(P[1] - P[0]) * s / 2, P[-1] + unit(P[-1] - P[-2]) * s / 2
    for way in (1, -1):
        edge, bend = [], []
        for i, p in enumerate(P):
            a = unit(p - P[i - 1]) if closed or i else unit(P[1] - p)
            b = unit(P[(i + 1) % n] - p) if closed or i < n - 1 else a
            k = unit(np.array([-a[1] - b[1], a[0] + b[0]]))
            edge.append(p + way * k * s / 2 / (k @ np.array([-a[1], a[0]])))
            bend.append(r + s / 2 * (-way if a[0] * b[1] - a[1] * b[0] > 0 else way))
        out = []
        for i, p in enumerate(edge):
            out += round_off([edge[i - 1], p, edge[(i + 1) % n]], bend[i], 7)[7:14] if soft[i] and bend[i] > s * .1 else [p]
        sides.append(out)
    return sides


def word(text, place, w, h, stroke, axis, lo, hi, gap=.25, mat=dark):
    wide = [stroke if c == 'I' else w for c in text]
    out, total, r = [], sum(wide) + (len(text) - 1) * gap * w, .34 * min(w, h)
    solid = lambda pts, a=lo, b=hi: prism([place(*q) for q in pts], axis, a, b, mat)
    for i, c in enumerate(text):
        x = -total / 2 + sum(wide[:i]) + i * gap * w
        spot = lambda a, b: (x + stroke / 2 + a * (wide[i] - stroke), -h / 2 + stroke / 2 + b * (h - stroke))
        for line in LETTERS[c]:
            if line == 'loop':
                hole, ring = stroke_sides([spot(*q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], stroke, r, [1] * 4, True)
                out.append(cut(solid(ring), solid(hole, lo - 1, hi + 1)))
            else:
                left, right = stroke_sides([spot(*q[:2]) for q in line], stroke, r, [len(q) > 2 for q in line])
                out.append(solid(left + right[::-1]))
    edge = [(-total, -h / 2), (total, -h / 2), (total, h / 2), (-total, h / 2)]
    return cut(fuse(*out), solid(edge, lo - 1, hi + 1), 'INTERSECT')


def brick(p, out, up, w, h, length, mat, taper=1.0):
    d = V(*out) / np.linalg.norm(V(*out))
    u = V(*up) - d * (V(*up) @ d)
    u = u / np.linalg.norm(u)
    a = np.cross(d, u)
    return loft('tool', [[tuple(V(*p) + d * k + a * x * w * q / 2 + u * y * h * q / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, q in ((0, 1), (length, taper))], mat)


def plug(p, out, up=(0, 1, 0), w=.17, h=.13, length=.26, mat=None):
    d, k = V(*out) / np.linalg.norm(V(*out)), mat or plug_black
    u = V(*up) - d * (V(*up) @ d)
    u = u / np.linalg.norm(u)
    q = V(*p)
    return [brick(q, d, u, w * 1.18, h * 1.25, length * .3, k), brick(q + d * length * .3, d, u, w, h, length * .6, k, .94), brick(q + d * length * .22 + u * h * .62, d, u, w * .4, h * .22, length * .5, plug_grey),
            tube('tool', [q + d * length * .9, q + d * length * 1.35], min(w, h) * .36, plug_black, sides=10)]


def clamp(p, d, r):
    p, d = V(*p), V(*d) / np.linalg.norm(V(*d))
    s = np.cross(d, V(0, 1, 0) if abs(d[1]) < .9 else V(0, 0, 1))
    s = s / np.linalg.norm(s)
    u = np.cross(s, d)
    return [rod(p - d * .055, p + d * .055, r, zinc, 28)] + [brick(p + u * (r - .02) + s * k * .05 + d * k * .02, u, d, .025, .07, .11, zinc) for k in (-1, 1)]


def triangles(o):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.triangulate(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def recolor(o, mat):
    o.data.materials.clear()
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.material_index = 0
    return o


def shell(skin, g, t, mat):
    return recolor(cut(triangles(skin('tool', g, mat)), triangles(skin('tool', g - t, mat)), first='MANIFOLD'), mat)


def sheet(skin, outline, axis, lo, hi, mat, g=.05, t=.12):
    return recolor(cut(shell(skin, g, t, mat), prism(outline, axis, lo, hi, mat), 'INTERSECT', 'MANIFOLD'), mat)


def inset(points, d):
    P = [np.array(p, float) for p in points]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))
    out = []
    for i, p in enumerate(P):
        a, b = p - P[i - 1], P[(i + 1) % len(P)] - p
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        n = np.array([-a[1], a[0]]) + np.array([-b[1], b[0]])
        n = n / np.linalg.norm(n) * (1 if area > 0 else -1)
        k = max(.35, abs(n @ np.array([-a[1], a[0]])))
        out.append(tuple(p + n * d / k))
    return out


def cab(name='cab', g=0, mat=paint):
    rings = []
    levels = [(13.2, -2.7, -29.05, 9.3), (14.1, -4.05, -28.95, 9.02), (15.5, -6.45, -28.75, 8.69), (17, -9, -28.45, 8.15), (18, -10.85, -28.1, 7.72),
              (18.55, -12.1, -27.75, 7.46), (18.95, -13.6, -27.2, 7.05), (19.2, -15.6, -26, 5.9), (19.3, -17.5, -24, 3.8)]
    for y, zf, zr, w in levels:
        zf, zr, w, r = zf + g, zr - g, w + g, []
        mid, half = (zf + zr) / 2, (zf - zr) / 2
        for i in range(120):
            a = 2 * math.pi * i / 120
            c, s = math.cos(a), math.sin(a)
            n = 9 if c > 0 else 11
            q = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
            x, zz = w * q * s, half * q * c
            if c > 0:
                zz -= (abs(x) / w) ** 2.5 * .8 * (zz / half)
            r.append((x, y + g, mid + zz))
        rings.append(r)
    return loft(name, rings, mat)


DOOR_F = [(-5.75, 13.6), (-5.6, 11), (-5.75, 7.4), (-6.2, 5.5), (-6.6, 5), (-17.1, 5.05), (-17.1, 18.6), (-14.2, 18.55), (-11.7, 18.15), (-9.95, 17.1), (-6.7, 14.15)]
DOOR_R = [(-17.1, 5.05), (-26.2, 5.15), (-26.9, 5.5), (-27.2, 6.4), (-27.35, 8.5), (-27.6, 11), (-27.55, 14.2), (-26.7, 17.3), (-26.0, 18.15), (-24.6, 18.55), (-17.1, 18.6)]

curve = lambda z, pairs: float(np.interp(z, *zip(*sorted(pairs))))


def smooth(z, pairs, w=.5):
    return float(np.mean([curve(z + d, pairs) for d in np.linspace(-w, w, 7)]))


V = lambda *p: np.array(p, float)


def tube(name, path, r, mat, ry=None, sides=16, bend=True):
    P = [V(*p) for p in path]
    R = list(r) if np.ndim(r) else [r] * len(P)
    Y = list(ry) if np.ndim(ry) else [ry] * len(P) if ry else R
    if bend and len(P) > 2:
        Q, A, B = [], [], []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
            for t in np.linspace(0, 1, 7)[:-1]:
                Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
                A.append(R[i] + (R[i + 1] - R[i]) * t)
                B.append(Y[i] + (Y[i + 1] - Y[i]) * t)
        P, R, Y = Q + [P[-1]], A + [R[-1]], B + [Y[-1]]
    rings, side = [], None
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        assert np.linalg.norm(t) > 1e-4, f'path degenerate at {p}'
        t = t / np.linalg.norm(t)
        if side is None:
            side = np.cross(t, V(0, 1, 0) if abs(t[1]) < .9 else V(0, 0, 1))
        side = side - t * side.dot(t)
        side = side / np.linalg.norm(side)
        up = np.cross(side, t)
        rings.append([tuple(p + side * R[i] * math.cos(a) + up * Y[i] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False)])
    return loft(name, rings, mat)


def rod(a, b, r, mat, sides=20):
    return tube('tool', [a, b], r, mat, sides=sides)


def box(lo, hi, mat):
    return prism([(lo[2], lo[1]), (hi[2], lo[1]), (hi[2], hi[1]), (lo[2], hi[1])], 'x', lo[0], hi[0], mat)


def beam(path, w, h, mat, along='z'):
    P = [V(*p) for p in path]
    o = [V(a * w / 2, b * h / 2, 0) if along == 'z' else V(0, b * h / 2, a * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return loft('tool', [[tuple(p + q) for q in o] for p in P], mat)


def lathe(profile, y, z, mat, sides=64):
    n = len(profile)
    P = [at(x, y + q * math.sin(a), z + q * math.cos(a)) for a in np.linspace(0, 2 * math.pi, sides, endpoint=False) for q, x in profile]
    return m.add('tool', P, [(i * n + j, i * n + (j + 1) % n, (i + 1) % sides * n + (j + 1) % n, (i + 1) % sides * n + j) for i in range(sides) for j in range(n)], mat)


def sweep(section, y, z, a0, a1, mat, steps=14):
    return loft('tool', [[(x, y + q * math.sin(a), z + q * math.cos(a)) for q, x in section] for a in np.radians(np.linspace(a0, a1, steps))], mat)


def around(y, z, r, deg, x):
    return x, y + r * math.sin(math.radians(deg)), z + r * math.cos(math.radians(deg))


def bolt(at_, out, size=.1, length=.5, mat=None):
    p, d = V(*at_), V(*out) / np.linalg.norm(out)
    return [tube('tool', [p, p + d * size * 1.1], size * 1.15, mat or zinc, sides=6), rod(p - d * length, p, size * .62, mat or zinc, 12)]


def one(name, *pieces):
    flat = []
    stack = list(pieces)
    while stack:
        p = stack.pop(0)
        if isinstance(p, (list, tuple)):
            stack = list(p) + stack
        else:
            flat.append(p)
    if len(flat) == 1:
        flat[0].name = name
        return flat[0]
    with bpy.context.temp_override(active_object=flat[0], selected_objects=flat, selected_editable_objects=flat):
        bpy.ops.object.join()
    flat[0].name = name
    return flat[0]


# Level engine/transmission coordinate frame (crank along z at x=y=0, rear block face at z=0, tipped by ANGLE at ENGINE)
ENGINE, ANGLE = V(0, 6.08, -3.75), math.radians(3.1)


def seat(p):
    x, y, z = p
    return ENGINE + V(x, y * math.cos(ANGLE) + z * math.sin(ANGLE), z * math.cos(ANGLE) - y * math.sin(ANGLE))


def unseat(p):
    x, y, z = V(*p) - ENGINE
    return V(x, y * math.cos(ANGLE) - z * math.sin(ANGLE), z * math.cos(ANGLE) + y * math.sin(ANGLE))


groups, now = {}, ['']


def start(name):
    groups[name], now[0] = [], name


def put(name, *pieces, twin=True, level=False):
    o = one(name, *pieces)
    if level:
        for v in o.data.vertices:
            v.co = at(*seat((v.co.x, v.co.z, -v.co.y)))
    groups[now[0]].extend(both(o) if twin else [o])
    return o


def nut(at_, out, size=.1, thick=.13, stud=.12):
    p, d = V(*at_), V(*out) / np.linalg.norm(out)
    return [tube('tool', [p, p + d * .03], size * 1.35, zinc, sides=20), tube('tool', [p, p + d * thick], size * 1.15, zinc, sides=6), rod(p - d * .1, p + d * (thick + stud), size * .62, zinc, 12)]


def helix(a, b, r, wire, turns, mat):
    a, b = V(*a), V(*b)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, V(0, 0, 1))
    s = s / np.linalg.norm(s)
    c = np.cross(d, s)
    return tube('tool', [a + (b - a) * t + r * (s * math.cos(2 * math.pi * turns * t) + c * math.sin(2 * math.pi * turns * t)) for t in np.linspace(0, 1, int(turns * 24))], wire, mat, sides=10, bend=False)


def eye(p, r, half, mat, axis=(0, 0, 1)):
    p, d = V(*p), V(*axis)
    return [rod(p - d * half, p + d * half, r, mat, 28), rod(p - d * (half + .04), p + d * (half + .04), r * .72, rubber, 24)]


def through(p, half, axis=(0, 0, 1), size=.12):
    p, d = V(*p), V(*axis)
    return bolt(p - d * half, -d, size, half * 2) + nut(p + d * half, d, size)


def pack(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j, data = json.loads(b[20:20 + n]), b[28 + n:]
    if 'KHR_mesh_quantization' in j.get('extensionsUsed', []):
        return
    kind, step, code = (np.int16, 32767, 5122) if os.path.basename(path) in ('body.glb', 'wheels.glb') else (np.int8, 127, 5120)
    normal = {p['attributes']['NORMAL'] for o in j['meshes'] for p in o['primitives'] if 'NORMAL' in p['attributes']}
    views = {}
    for i, a in enumerate(j['accessors']):
        views.setdefault(a['bufferView'], []).append(i)
    parts = []
    for k, v in enumerate(j['bufferViews']):
        raw = data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        if k in views and set(views[k]) <= normal:
            q = np.frombuffer(raw, np.float32).reshape(-1, 3)
            raw = np.pad(np.round(np.clip(q, -1, 1) * step).astype(kind), ((0, 0), (0, 1))).tobytes()
            v['byteStride'] = 4 * kind().itemsize
            for i in views[k]:
                j['accessors'][i].update(componentType=code, normalized=True)
                for key in ('min', 'max'):
                    j['accessors'][i].pop(key, None)
        v['byteOffset'], v['byteLength'] = sum(map(len, parts)), len(raw)
        parts.append(raw + b'\0' * (-len(raw) % 4))
    out = b''.join(parts)
    j['buffers'][0]['byteLength'] = len(out)
    for key in ('extensionsUsed', 'extensionsRequired'):
        j[key] = j.get(key, []) + ['KHR_mesh_quantization']
    head = json.dumps(j, separators=(',', ':')).encode()
    head += b' ' * (-len(head) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(head) + len(out)) + struct.pack('<I4s', len(head), b'JSON') + head + struct.pack('<I4s', len(out), b'BIN\0') + out)


def finish(path, group):
    for o in group:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        for mod in list(o.modifiers):
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_apply=True)
    pack(path)


DOOR_OPENING = {
    'front': [(-8.5, 12.7), (-15.3, 12.75), (-15.68, 12.4), (-15.72, 11.2), (-15.42, 10.75), (-15.45, 9.2), (-15.05, 7.2), (-14.75, 6.78), (-9.6, 6.78), (-8.65, 7.3), (-8, 8.3), (-7.88, 9.9), (-8.3, 10.9), (-7.95, 11.5), (-8.05, 12.4)],
    'rear': [(-18.25, 12.7), (-25.6, 12.75), (-25.95, 12.4), (-26, 11.4), (-25.75, 10.9), (-25.7, 9.8), (-25.1, 8.4), (-24.1, 6.8), (-23.8, 6.65), (-20.2, 6.65), (-19, 7.05), (-18.15, 7.6), (-18.02, 9.9), (-18.3, 10.9), (-18, 11.5), (-18.05, 12.4)],
}
