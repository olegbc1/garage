"""Build the 33-gal fuel package, brake plumbing and harnesses. Routing is illustrative."""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
AXLE = -BASE
line = m.material('hard_line', (.33, .37, .33), .62, .45)
tank_mat = m.material('fuel_hdpe', (.065, .067, .068), 0, .7)
loom = m.material('wiring_loom', (.036, .042, .045), 0, .8)


def route(path, r=.045, mat=line):
    return tube('tool', path, r, mat, sides=10)


def single(name, *pieces):
    return put(name, *pieces, twin=False)


start('systems')
# The larger tank is represented by a contoured shell; internal volume is not inferred from this mesh.
sections = [(-18.95, 1.9, 3.45, 3.18, 4.4), (-19.25, 1.44, 3.79, 3.04, 4.82),
            (-21.0, 1.28, 3.92, 3.02, 4.92), (-27.4, 1.28, 3.92, 3.02, 4.92),
            (-28.3, 1.2, 3.93, 3.02, 5.42), (-30.9, 1.2, 3.93, 3.03, 5.43),
            (-32.4, 1.12, 3.92, 3.05, 5.05), (-33.6, 1.15, 3.87, 3.09, 4.87),
            (-34.0, 1.5, 3.63, 3.26, 4.65)]

def cross(z, x0, x1, lo, hi):
    return [(x, y, z) for x, y in round_off([(x0, lo), (x1, lo), (x1, hi), (x0, hi)], .29, 7)]

single('fuel_tank', loft('tool', [cross(*s) for s in sections], tank_mat),
       loft('tool', [cross(z, a - .035, b + .035, y + .7, y + .76) for z, a, b, y, _ in sections], tank_mat),
       [route([(x, 3.1, -19.6), (x, 2.995, -21.0), (x, 2.995, -31.6), (x, 3.2, -33.5)], .07, tank_mat)
        for x in (1.8, 2.6, 3.42)])
strap = [(4.28, 4.95), (4.02, 4.84), (4.02, 3.31), (3.82, 2.96), (1.4, 2.96), (1.18, 3.18), (1.17, 4.7), (.92, 4.9)]
for i, z in enumerate((-21.8, -28.7, -32.0), 1):
    single(f'fuel_tank_strap_{i}', prism(ribbon(strap, .055), 'z', z - .18, z + .18, steel),
           bolt((4.24, 4.94, z), (0, -1, 0), .09, .27), bolt((.94, 4.88, z), (0, -1, 0), .09, .27))
pump = V(2.65, 5.44, -29.6)
single('fuel_pump_module', rod(pump, pump + V(0, .12, 0), .68, steel, 40),
       rod(pump + V(0, .12, 0), pump + V(0, .18, 0), .55, dark, 36),
       [brick(pump + V(.61 * math.cos(a), .115, .61 * math.sin(a)), (0, 1, 0), (math.cos(a), 0, math.sin(a)), .15, .09, .05, zinc) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)],
       plug(pump + V(-.21, .16, -.08), (-1, 0, 0)))
neck = V(3.42, 4.91, -32.92)
filler = [neck, (3.66, 5.52, -32.84), (4.32, 6.3, -32.21), (5.7, 6.85, -31.9), (7.93, 7.37, -31.81), (8.85, 9.4, -31.81), (9.35, 10.62, -31.81)]
single('fuel_filler_tube', tube('tool', filler, [.22, .22, .22, .22, .22, .28, .34], dark, sides=28), clamp(neck + V(.08, .17, 0), (.37, 1, .12), .25),
       route([(p[0] - .17, p[1] + .09, p[2] + .25) for p in filler], .071, rubber))
single('fuel_supply_line', route([pump + V(.32, .22, 0), (3.43, 5.65, -28.8), (4.24, 5.1, -27.9), (4.44, 4.42, -26), (4.45, 4.39, -14), (4.43, 4.4, -6.4), (4.12, 5.18, -4.8), (3.97, 6.18, -3.79), (3.1, 8.36, -3.39), (2.21, 9.7, -3.2)]))

# Brake hydraulics: ABS valve block, shaped hard lines and flex-hose connections at the corners.
a = V(4.78, 7.8, 1.88)
single('abs_unit', box(a + V(-.44, -.38, -.25), a + V(.44, .4, .26), cast),
       rod(a + V(0, -.045, .23), a + V(0, -.045, .87), .3, frame_black, 32),
       box(a + V(-.48, -.4, -.58), a + V(.48, .43, -.23), dark),
       [box(a + V(x, -.36, -.62), a + V(x + .026, .38, -.57), frame_black) for x in np.linspace(-.39, .39, 9)],
       plug(a + V(.29, -.36, -.42), (0, -1, 0), (0, 0, 1), .28, .18, .21),
       [bolt(a + V(x, .42, -.4), (0, 1, 0), .062, .28) for x in (-.38, .38)])


def brake(name, port, run):
    start_p = a + V(.18 * (port % 4) - .27, .4, .13 - (port // 4) * .26)
    single(name, route([start_p, start_p + V(0, .32 + .06 * port, 0), *run], .033),
           tube('tool', [start_p, start_p + V(0, .13, 0)], .068, zinc, sides=6))


brake('brake_line_front_left', 0, [(4.28, 8.38, 1.53), (4.35, 7.15, 1.1), (4.42, 6.28, .05), (4.52, 6.2, -1.65), (4.74, 6.2, -1.95)])
brake('brake_line_front_right', 1, [(4.05, 8.65, 2.4), (4.04, 6.4, 2.65), (3.6, 3.75, 2.89), (2.7, 3.15, 2.8), (-2.8, 3.15, 2.8), (-3.62, 3.7, 2.76), (-4.08, 5.87, 2.35), (-4.4, 6.25, .17), (-4.52, 6.2, -1.65), (-4.74, 6.2, -1.95)])
for i, side in enumerate((1, -1)):
    x = 4.25 - i * .12
    rear = [(x, 5.0, -29.1), (x, 6.21, AXLE + 4.45), (x, 6.45, AXLE + 1.7)]
    if side < 0:
        rear += [(2.0, 6.8, AXLE + 1.42), (-2.82, 6.78, AXLE + 1.4), (-4.19, 6.37, AXLE + .18)]
    brake(f'brake_line_rear_{i}', 2 + i, [(x, 8.43 + .08 * i, 1.24), (x, 6.12, .1), (x - .15, 5.6, -3.3),
          (x + .14, 4.62 - .12 * i, -6.5), (x + .15, 4.55 - .12 * i, -17), (x + .15, 4.56 - .12 * i, -26), *rear, (side * 4.7, 6.5, AXLE - 1.6)])
for i in (0, 1):
    brake(f'brake_line_master_{i}', 4 + i, [(4.34 + i * .16, 8.94, .4), (4.1 + i * .16, 10.5, -.43 - i * .3), (3.18, 11.13, -1.1 - i * .54)])
single('chassis_harness', route([(4.7, 9.7, 2.38), (4.53, 8.1, 1.05), (4.61, 6.24, -2.62), (4.83, 5.18, -6.25), (4.78, 5.1, -14.9), (4.81, 5.1, -25.1), (4.57, 5.6, -29.4), (4.32, 6.75, AXLE + 2.7), (4.5, 6.7, AXLE - 3.1), (4.55, 6.35, -48.1)], .085, loom),
       [box((4.66, 4.95, z - .12), (4.92, 5.22, z + .12), frame_black) for z in (-8, -12, -16, -20, -24)])

# Air lines along the inside of the rail; fittings and the compressor are part of chassis.py.
for i in range(2):
    x = -4.49 + .08 * i
    single(f'air_suspension_line_{i}', route([(x, 6.36 + i * .06, .75), (x, 5.63, -2.5), (x, 5.06, -6.35),
           (x - .18, 4.96, -19.68), (x - .14, 4.99, -27.2), (-3.8, 5.48, AXLE + 9.69 - .12 * i), (-2.38, 5.56 + i * .12, AXLE + 8.48)], .033, loom))
for name, parts in groups.items():
    finish(f'{OUT}/{name}.glb', parts)
