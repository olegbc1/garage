"""Builds engine.glb for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4 (3.0L I6 Hurricane HO).

Visual engine-bay geometry only (driveline/exhaust and cabin belong to other modules):
- Sculpted 3.0L Hurricane HO die-cast aluminum inline-6 block, bedplate, oil pan, drain plug & spin-on oil filter
- Ribbed DOHC valve cover, 6 individual coil-on-plug packs with connectors, acoustic Hurricane HO cover & 0W-40 oil cap
- Twin low-inertia turbochargers (passenger side, cyls 1-3 & 4-6) with spiral volutes, CHRA, wastegate actuators & oil/coolant lines
- Engine-mounted water-to-air Charge Air Cooler (CAC) & sculpted crossover charge pipes + intake runners
- Front accessory drive: 240A alternator, crank/water-pump/tensioner/idler pulleys & serpentine belt
- Cooling pack: finned radiator with end tanks, A/C condenser, dual-fan shroud, upper/lower radiator & intercooler hoses
- Passenger-front clamp-fastened 3.0L HO airbox, pleated cylindrical air filter, clamp & twin-branch intake duct
- Dual OAT cooling reservoirs (engine + dedicated intercooler), Stop/Start dual 12V batteries + terminals + ground stud,
  underhood PDC fuse box, brake master cylinder/booster/reservoir, washer reservoir & routed wiring harness.

Run from repo root:
  /home/hermes/.local/venvs/garage-bpy/bin/python car-src/ram-1500-2027/powertrain.py OUT_FOLDER
"""
from shapes import *  # noqa: F403

OUT = sys.argv[1]


def add(name, *pieces):
    """Register a single-sided engine-bay node (shapes.put defaults twin=True)."""
    return put(name, *pieces, twin=False)


def rbox(lo, hi, r, mat, steps=4):
    """Rounded-corner vertical prism (plan-view rounded rectangle extruded along Y)."""
    pts = round_off([(lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2])], r, steps)
    return prism(pts, 'y', lo[1], hi[1], mat)


def volute(cx, cy, cz, r_orbit, r_start, r_end, mat, flip_x=1.0, outlet_dir=(0, 1, 0), steps=20):
    """Spiral turbocharger volute scroll around Z axis with tangential outlet."""
    path, radii = [], []
    for i in range(steps):
        t = i / (steps - 1)
        a = math.radians(-30 + 345 * t)
        rr = r_orbit * (0.72 + 0.34 * t)
        path.append((cx + flip_x * rr * math.cos(a), cy + rr * math.sin(a), cz))
        radii.append(r_start + (r_end - r_start) * t)
    d = V(*outlet_dir) / np.linalg.norm(outlet_dir)
    last = V(*path[-1])
    path.append(tuple(last + d * (r_end * 2.2)))
    radii.append(r_end * 1.05)
    return tube('tool', path, radii, mat, sides=16, bend=False)


def pulley(cx, cy, cz, r, w, mat, bolt_mat=zinc):
    """Grooved front accessory pulley with hub and center fastener."""
    return [
        rod((cx, cy, cz - w * 0.5), (cx, cy, cz + w * 0.5), r, mat, 28),
        rod((cx, cy, cz - w * 0.58), (cx, cy, cz - w * 0.42), r * 1.06, steel, 28),
        rod((cx, cy, cz + w * 0.42), (cx, cy, cz + w * 0.58), r * 1.06, steel, 28),
        rod((cx, cy, cz - w * 0.62), (cx, cy, cz + w * 0.65), r * 0.38, cast, 18),
        bolt((cx, cy, cz + w * 0.65), (0, 0, 1), min(0.11, r * 0.22), 0.18, bolt_mat),
    ]


def hose(path, r, mat, clamps=True):
    """Routed coolant/vacuum/charge hose with optional end clamps."""
    pieces = [tube('tool', path, r, mat, sides=16)]
    if clamps and len(path) >= 2:
        p0, p1 = V(*path[0]), V(*path[1])
        pe, pp = V(*path[-1]), V(*path[-2])
        d0 = (p1 - p0) / np.linalg.norm(p1 - p0)
        de = (pe - pp) / np.linalg.norm(pe - pp)
        pieces += clamp(p0 + d0 * 0.14, d0, r + 0.03)
        pieces += clamp(pe - de * 0.14, de, r + 0.03)
    return pieces


def hex_cap(cx, cy, cz, r, h, mat):
    """Ribbed twist-on fluid reservoir or oil fill cap."""
    pieces = [
        rod((cx, cy, cz), (cx, cy + h * 0.35, cz), r * 0.84, black, 20),
        rod((cx, cy + h * 0.35, cz), (cx, cy + h, cz), r, mat, 24),
        rod((cx, cy + h, cz), (cx, cy + h + 0.05, cz), r * 0.78, mat, 24),
    ]
    for k in range(8):
        a = 2 * math.pi * k / 8
        rx, rz = cx + (r + 0.02) * math.cos(a), cz + (r + 0.02) * math.sin(a)
        pieces.append(rod((rx, cy + h * 0.4, rz), (rx, cy + h * 0.96, rz), 0.035, mat, 8))
    return pieces


# =====================================================================
# ENGINE BAY (3.0L I6 HURRICANE HO TWIN TURBO)
# =====================================================================
start('engine')

# ---- 1. Engine Block (die-cast aluminum I6 block, ribbed crankcase, cylinder head & front timing cover)
block_pieces = [
    # Main deep-skirt die-cast aluminum I6 cylinder block
    rbox((-1.32, 5.42, -3.28), (1.32, 8.25, 3.28), 0.18, aluminum),
    # Cylinder head casting (slightly wider deck)
    rbox((-1.44, 8.25, -3.22), (1.44, 9.22, 3.22), 0.16, cast),
    # Front timing chain cover
    rbox((-1.25, 5.55, 3.25), (1.25, 9.10, 3.55), 0.16, aluminum),
    # Rear bellhousing flange
    rbox((-1.62, 5.35, -3.42), (1.62, 7.85, -3.22), 0.25, cast),
    # Cast structural crankcase ribs (both sides)
    *[box((-1.42, 5.85, z - 0.07), (1.42, 8.05, z + 0.07), aluminum) for z in np.linspace(-2.6, 2.6, 7)],
    # Horizontal stiffener rail along block skirt
    box((-1.40, 6.25, -3.15), (1.40, 6.45, 3.15), aluminum),
    # Integrated exhaust-side cylinder head bosses (passenger side, x < 0)
    *[rod((-1.42, 8.65, z), (-1.68, 8.65, z), 0.22, cast, 16) for z in np.linspace(-2.45, 2.45, 6)],
    # Timing cover perimeter bolts
    *[bolt((x, y, 3.55), (0, 0, 1), 0.055, 0.14, zinc)
      for x, y in ((-1.05, 6.0), (-1.05, 7.4), (-1.05, 8.7), (1.05, 6.0), (1.05, 7.4), (1.05, 8.7), (0.0, 8.95))],
]
add('engine_block', block_pieces)

# ---- 2. Sculpted DOHC Valve Cover (separate visual detail node)
vc_pieces = [
    rbox((-1.50, 9.22, -3.18), (1.50, 10.38, 3.18), 0.20, gloss_black),
    # Twin camshaft humps along length of I6
    rbox((-1.32, 10.35, -3.05), (-0.52, 10.66, 3.05), 0.14, gloss_black),
    rbox((0.52, 10.35, -3.05), (1.32, 10.66, 3.05), 0.14, gloss_black),
    # Recessed center spark-plug valley
    box((-0.52, 10.34, -2.95), (0.52, 10.46, 2.95), dark),
    # Valve cover perimeter flange & bolts
    rbox((-1.56, 9.20, -3.24), (1.56, 9.36, 3.24), 0.20, black),
    *[bolt((s * 1.48, 9.36, z), (0, 1, 0), 0.05, 0.14, zinc) for s in (-1, 1) for z in np.linspace(-2.8, 2.8, 6)],
    # PCV breather boss at rear driver corner
    rod((1.15, 10.45, -2.45), (1.15, 10.82, -2.45), 0.22, black, 18),
]
add('valve_cover', vc_pieces)

# ---- 3. Hurricane HO Acoustic Engine Cover (sculpted top shroud)
cover_pieces = [
    rbox((-1.18, 10.66, -2.48), (1.18, 10.94, 2.18), 0.22, black),
    # Raised center spine & twin silver/aluminum accent strips
    rbox((-0.38, 10.92, -2.25), (0.38, 11.04, 1.95), 0.10, gloss_black),
    box((-0.88, 10.93, -2.05), (-0.72, 10.99, 1.65), aluminum),
    box((0.72, 10.93, -2.05), (0.88, 10.99, 1.65), aluminum),
    # Transverse acoustic ribs
    *[box((-1.05, 10.92, z - 0.04), (1.05, 10.97, z + 0.04), dark) for z in np.linspace(-1.8, 1.2, 5)],
]
add('engine_cover', cover_pieces)

# ---- 4. Oil Fill Cap (0W-40 MS-A0921, driver-front of valve cover)
add('oil_fill_cap',
    rod((0.85, 10.64, 1.80), (0.85, 10.88, 1.80), 0.30, black, 22),
    hex_cap(0.85, 10.88, 1.80, 0.35, 0.36, yellow_cap))

# ---- 5. Oil Pan (stepped sump, windage flange & perimeter bolts)
pan_pieces = [
    rbox((-1.38, 4.78, -2.98), (1.38, 5.42, 2.78), 0.18, frame_black),
    # Deep rear sump
    rbox((-1.26, 4.15, -2.88), (1.26, 4.82, 0.65), 0.18, frame_black),
    # Shallow front clearance section over front crossmember/axle
    rbox((-1.22, 4.55, 0.65), (1.22, 4.82, 2.65), 0.16, frame_black),
    # Sump stiffening ribs
    *[box((-1.15, 4.12, z - 0.05), (1.15, 4.20, z + 0.05), dark) for z in np.linspace(-2.5, 0.3, 6)],
    # Oil pan mounting flange bolts
    *[bolt((s * 1.34, 5.38, z), (0, -1, 0), 0.045, 0.12, zinc) for s in (-1, 1) for z in np.linspace(-2.6, 2.4, 7)],
]
add('oil_pan', pan_pieces)

# ---- 6. Oil Drain Plug (rear sump bottom)
add('oil_drain_plug',
    rod((0.0, 4.14, -2.20), (0.0, 4.20, -2.20), 0.24, cast, 18),
    bolt((0.0, 4.14, -2.20), (0, -1, 0), 0.15, 0.22, zinc))

# ---- 7. Spin-On Oil Filter (driver-side lower block)
add('oil_filter',
    # Filter adapter housing + cooler block
    rbox((1.22, 5.55, 0.15), (1.88, 6.08, 1.05), 0.10, aluminum),
    # Spin-on Mopar canister with fluted grip base
    rod((1.55, 4.68, 0.60), (1.55, 5.60, 0.60), 0.44, blue_cap, 28),
    rod((1.55, 4.62, 0.60), (1.55, 4.72, 0.60), 0.40, blue_cap, 12),
    rod((1.55, 5.58, 0.60), (1.55, 5.66, 0.60), 0.46, rubber, 24))

# ---- 8. Six Inline Ignition Coils (coil-on-plug along cylinder centerline)
coil_pieces = []
for z in np.linspace(-2.4, 2.4, 6):
    coil_pieces += [
        # Spark plug tube boot
        rod((0.0, 9.45, z), (0.0, 10.52, z), 0.16, rubber, 16),
        # Coil pack top head
        rbox((-0.34, 10.52, z - 0.22), (0.34, 10.86, z + 0.22), 0.06, plug_black),
        # Mounting ear & hold-down bolt
        box((0.28, 10.54, z - 0.10), (0.50, 10.66, z + 0.10), plug_black),
        bolt((0.42, 10.66, z), (0, 1, 0), 0.045, 0.12, zinc),
        # 3-pin electrical connector facing driver side
        plug((0.32, 10.70, z), (1, 0, 0), (0, 1, 0), 0.14, 0.11, 0.20),
    ]
add('ignition_coils', coil_pieces)

# ---- 9. Twin Low-Inertia Turbochargers (passenger side, x < 0: front cyls 1-3, rear cyls 4-6)
def build_turbo(cx, cy, cz):
    return [
        # Turbine housing (cast iron, rearward half) with spiral volute
        volute(cx, cy, cz - 0.28, 0.34, 0.16, 0.30, cast, flip_x=-1.0, outlet_dir=(0, -1, -0.35)),
        rod((cx, cy, cz - 0.56), (cx, cy, cz - 0.08), 0.42, cast, 24),
        # Center CHRA bearing housing
        rod((cx, cy, cz - 0.10), (cx, cy, cz + 0.14), 0.32, steel, 22),
        # Compressor housing (aluminum, forward half) with spiral volute + V-band clamp
        volute(cx, cy, cz + 0.34, 0.36, 0.16, 0.32, aluminum, flip_x=-1.0, outlet_dir=(0.2, 1.0, 0.15)),
        rod((cx, cy, cz + 0.12), (cx, cy, cz + 0.62), 0.44, aluminum, 24),
        rod((cx, cy, cz + 0.08), (cx, cy, cz + 0.16), 0.48, zinc, 26),
        # Electronic wastegate actuator canister & linkage rod
        rod((cx - 0.52, cy + 0.48, cz - 0.05), (cx - 0.52, cy + 0.48, cz + 0.42), 0.18, black, 18),
        rod((cx - 0.48, cy + 0.44, cz - 0.05), (cx - 0.32, cy + 0.16, cz - 0.34), 0.045, zinc, 10),
        # Integrated exhaust manifold runners from cylinder head to turbine inlet
        tube('tool', [(-1.42, 8.65, cz + 0.45), (-1.95, 8.20, cz + 0.10), (cx + 0.25, cy + 0.15, cz - 0.25)], 0.18, cast, sides=14),
        tube('tool', [(-1.42, 8.65, cz - 0.45), (-1.95, 8.20, cz - 0.35), (cx + 0.25, cy + 0.10, cz - 0.30)], 0.18, cast, sides=14),
    ]

add('turbo_front', build_turbo(-2.35, 7.60, 1.50))
add('turbo_rear', build_turbo(-2.35, 7.45, -1.60))

# ---- 10. Turbo Oil/Coolant Lines & Exhaust Downpipe Stubs
add('turbo_lines',
    # Oil feed lines from block to both turbo CHRAs
    tube('tool', [(-1.35, 7.20, 1.50), (-1.85, 7.95, 1.50), (-2.35, 7.92, 1.50)], 0.055, steel, sides=10),
    tube('tool', [(-1.35, 7.10, -1.60), (-1.85, 7.80, -1.60), (-2.35, 7.77, -1.60)], 0.055, steel, sides=10),
    # Oil drain lines to lower block
    tube('tool', [(-2.35, 7.28, 1.50), (-1.95, 6.45, 1.45), (-1.36, 5.95, 1.40)], 0.09, steel, sides=12),
    tube('tool', [(-2.35, 7.13, -1.60), (-1.95, 6.35, -1.55), (-1.36, 5.85, -1.50)], 0.09, steel, sides=12),
    # Exhaust downpipe stubs heading down/rearward toward converters
    tube('tool', [(-2.35, 7.22, 1.15), (-2.65, 6.45, 0.35), (-2.60, 5.65, -0.60)], 0.28, rust, sides=16),
    tube('tool', [(-2.35, 7.05, -1.95), (-2.60, 6.15, -2.75), (-2.50, 5.20, -3.45)], 0.28, rust, sides=16))

# ---- 11. Engine-Mounted Water-to-Air Charge Air Cooler (CAC) & Intake Plenum (driver side)
cac_pieces = [
    # Main finned aluminum CAC core housing
    rbox((1.42, 8.70, -2.35), (3.08, 10.28, 2.35), 0.16, aluminum),
    # Cooling fins along outer face
    *[box((3.04, 8.82, z - 0.04), (3.14, 10.16, z + 0.04), cast) for z in np.linspace(-2.1, 2.1, 16)],
    # Front & rear cast end tanks
    rbox((1.48, 8.66, 2.28), (3.02, 10.32, 2.62), 0.14, cast),
    rbox((1.48, 8.66, -2.62), (3.02, 10.32, -2.28), 0.14, cast),
    # Electronic throttle body at front of CAC
    rod((2.25, 9.52, 2.60), (2.25, 9.52, 3.05), 0.42, aluminum, 24),
    rbox((2.58, 9.25, 2.64), (2.92, 9.75, 3.02), 0.06, black),
    # 6 sculpted intake manifold runners from CAC plenum into cylinder head
    *[tube('tool', [(1.65, 9.05, z), (1.42, 8.82, z), (1.28, 8.68, z)], 0.22, black, sides=14, bend=False)
      for z in np.linspace(-2.2, 2.2, 6)],
    # Charge-pipe crossover from front turbo over front of engine to throttle body
    hose([(-2.35, 8.20, 1.85), (-1.95, 9.65, 3.25), (-0.45, 9.95, 3.72), (1.45, 9.75, 3.55), (2.25, 9.52, 3.05)], 0.28, black),
    # Rear turbo compressor outlet pipe merging into front crossover
    hose([(-2.35, 8.05, -1.25), (-2.15, 9.55, -0.35), (-2.05, 9.72, 1.55), (-1.95, 9.65, 3.15)], 0.24, black),
]
add('intercooler_cac', cac_pieces)

# ---- 12. 240A Alternator (driver-front accessory drive)
alt_pieces = [
    # Slotted aluminum alternator body
    rod((2.35, 8.00, 2.88), (2.35, 8.00, 3.92), 0.60, aluminum, 28),
    # Stator iron core band in middle
    rod((2.35, 8.00, 3.22), (2.35, 8.00, 3.58), 0.62, steel, 28),
    # Rear rectifier cover & B+ terminal boot
    rod((2.35, 8.00, 2.74), (2.35, 8.00, 2.90), 0.54, black, 24),
    rbox((2.68, 8.22, 2.76), (2.94, 8.48, 2.98), 0.05, red_cap),
    # Mounting brackets to block
    box((1.30, 7.72, 3.05), (2.05, 8.22, 3.35), cast),
    # Alternator front pulley
    pulley(2.35, 8.00, 4.02, 0.34, 0.22, steel),
]
add('alternator_240a', alt_pieces)

# ---- 13. Front Accessory Pulleys (crank harmonic balancer, water pump, A/C compressor, tensioner, idler)
add('front_pulleys',
    # Crankshaft harmonic balancer
    pulley(0.0, 6.20, 3.72, 0.68, 0.28, frame_black),
    # Water pump pulley (upper center)
    pulley(0.0, 8.25, 3.72, 0.44, 0.24, steel),
    # A/C compressor body & clutch pulley (passenger lower)
    rod((-1.75, 6.65, 2.55), (-1.75, 6.65, 3.55), 0.54, aluminum, 24),
    pulley(-1.75, 6.65, 3.72, 0.42, 0.24, frame_black),
    # Automatic belt tensioner & idler pulleys
    pulley(1.18, 8.75, 3.72, 0.28, 0.22, black),
    pulley(-1.25, 8.05, 3.72, 0.26, 0.22, steel))

# ---- 14. Serpentine Accessory Belt
add('accessory_belt',
    tube('tool', [
        (0.0, 5.56, 3.72),
        (2.45, 7.72, 3.72),
        (2.55, 8.28, 3.72),
        (1.22, 9.00, 3.72),
        (0.0, 8.66, 3.72),
        (-1.32, 8.25, 3.72),
        (-2.10, 6.65, 3.72),
        (-1.60, 6.25, 3.72),
        (0.0, 5.56, 3.72),
    ], 0.085, rubber, sides=12, bend=False))

# ---- 15. 3.0L HO Engine Air Cleaner Filter Box (passenger-front corner, clamp-fastened)
airbox_pieces = [
    # Lower airbox housing with mounting feet
    rbox((-7.38, 8.80, 1.05), (-4.42, 10.55, 4.35), 0.26, black),
    # Upper ribbed lid with latch clips
    rbox((-7.44, 10.52, 1.00), (-4.36, 11.38, 4.40), 0.28, gloss_black),
    *[box((-7.15, 11.36, z - 0.06), (-4.65, 11.44, z + 0.06), black) for z in np.linspace(1.5, 3.9, 5)],
    # Front cold-air snorkel duct to core support
    rbox((-6.65, 9.95, 4.32), (-5.20, 10.95, 5.35), 0.16, black),
    # MAF/IAT sensor plug on outlet neck
    plug((-4.42, 10.52, 2.60), (0, 1, 0), (0, 0, 1), 0.16, 0.14, 0.24),
    # Main intake duct to twin turbos (splits to front and rear turbo inlets)
    tube('tool', [(-4.40, 10.10, 2.60), (-3.55, 9.65, 2.45), (-2.95, 8.65, 2.25), (-2.35, 7.60, 2.10)], 0.36, black, sides=18),
    tube('tool', [(-3.45, 9.55, 2.35), (-3.25, 8.75, 0.55), (-2.95, 7.95, -0.75), (-2.35, 7.45, -1.00)], 0.30, black, sides=16),
]
add('air_filter_box', airbox_pieces)

# ---- 16. Pleated Cylindrical Air Filter (visible service item inside airbox)
filter_pieces = [
    rod((-5.90, 9.32, 2.70), (-5.90, 11.08, 2.70), 0.90, filter_paper, 32),
    # End caps (molded urethane)
    rod((-5.90, 9.25, 2.70), (-5.90, 9.42, 2.70), 0.94, black, 28),
    rod((-5.90, 10.98, 2.70), (-5.90, 11.15, 2.70), 0.94, black, 28),
]
add('air_filter', filter_pieces)

# ---- 17. Air Filter Outlet Clamp (zinc worm-gear band clamp)
add('air_filter_clamp',
    clamp((-4.40, 10.10, 2.60), (1, 0, 0), 0.43),
    box((-4.48, 10.48, 2.48), (-4.32, 10.66, 2.72), zinc))

# ---- 18. Cooling Pack: Radiator (finned aluminum core + molded end tanks + mounting pins)
rad_pieces = [
    # Main aluminum radiator core
    box((-5.42, 5.25, 5.45), (5.42, 10.55, 6.12), aluminum),
    # Horizontal fin louvers across front/back faces
    *[box((-5.38, y - 0.04, 5.42), (5.38, y + 0.04, 6.15), cast) for y in np.linspace(5.55, 10.25, 14)],
    # Left & right molded composite end tanks
    rbox((-5.84, 5.12, 5.28), (-5.38, 10.68, 6.32), 0.14, black),
    rbox((5.38, 5.12, 5.28), (5.84, 10.68, 6.32), 0.14, black),
    # Upper radiator support rail
    box((-5.85, 10.58, 5.32), (5.85, 10.78, 6.26), frame_black),
]
add('radiator', rad_pieces)

# ---- 19. Cooling Pack: A/C Condenser + Dual Electric Cooling Fan Shroud
shroud_pieces = [
    # A/C condenser & low-temp intercooler heat exchanger ahead of radiator
    box((-5.15, 5.55, 6.24), (5.15, 10.25, 6.56), cast),
    rod((-5.25, 5.55, 6.40), (-5.25, 10.25, 6.40), 0.18, aluminum, 16),
    rod((5.25, 5.55, 6.40), (5.25, 10.25, 6.40), 0.18, aluminum, 16),
    # Fan shroud frame behind radiator
    rbox((-5.35, 5.35, 4.92), (5.35, 10.45, 5.42), 0.18, black),
    # Dual electric fan hubs & stator rings
    *[rod((fx, 7.90, 4.82), (fx, 7.90, 5.32), 0.55, dark, 22) for fx in (-2.45, 2.45)],
    *[tube('tool', [(fx + 1.95 * math.cos(a), 7.90 + 1.95 * math.sin(a), 5.06)
                    for a in np.linspace(0, 2 * math.pi, 28)], 0.11, gloss_black, sides=10, bend=False)
      for fx in (-2.45, 2.45)],
]
add('cooling_fan_shroud', shroud_pieces)

# ---- 20. Routed Coolant & Intercooler Hoses
add('coolant_hoses',
    # Upper radiator hose (engine front thermostat housing to driver-side top radiator neck)
    hose([(0.95, 8.95, 3.45), (2.45, 9.55, 4.35), (4.45, 9.85, 4.95), (5.38, 9.95, 5.55)], 0.24, rubber),
    # Lower radiator hose (passenger-side bottom radiator neck to water pump inlet)
    hose([(-5.38, 5.85, 5.55), (-4.10, 5.75, 4.65), (-2.35, 6.15, 4.15), (-0.65, 6.85, 3.55)], 0.25, rubber),
    # Engine coolant reservoir overflow/degas line
    hose([(4.55, 10.15, 1.85), (3.45, 10.35, 3.25), (1.35, 9.55, 3.55)], 0.09, rubber),
    # Intercooler CAC coolant supply & return hoses (intercooler reservoir <-> CAC <-> front heat exchanger)
    hose([(4.60, 10.10, 3.85), (3.75, 10.05, 3.15), (2.95, 9.85, 2.45)], 0.12, rubber),
    hose([(2.95, 9.05, 2.45), (3.85, 8.75, 3.85), (4.85, 8.45, 5.35), (5.15, 8.20, 6.25)], 0.12, rubber))

# ---- 21. Engine Coolant Reservoir (16.17 qt OAT circuit, driver fender apron)
add('coolant_reservoir',
    # Translucent upper shell + purple OAT coolant lower fill level
    rbox((4.42, 9.40, 0.52), (6.48, 10.42, 2.58), 0.24, coolant_purple),
    rbox((4.42, 10.38, 0.52), (6.48, 11.18, 2.58), 0.24, lens),
    # Molded seam & mounting bracket
    box((4.36, 10.32, 0.48), (6.54, 10.44, 2.62), plug_grey),
    hex_cap(5.45, 11.18, 1.55, 0.32, 0.36, black))

# ---- 22. Dedicated Intercooler Coolant Reservoir (4.33 qt OAT circuit, forward of engine bottle)
add('intercooler_reservoir',
    rbox((4.52, 9.50, 3.02), (6.28, 10.32, 4.58), 0.22, coolant_purple),
    rbox((4.52, 10.28, 3.02), (6.28, 10.98, 4.58), 0.22, lens),
    box((4.48, 10.24, 2.98), (6.32, 10.34, 4.62), plug_grey),
    hex_cap(5.40, 10.98, 3.80, 0.28, 0.34, black))

# ---- 23. Stop/Start Dual 12V Battery System (Main 700A + Pos/Neg Posts + Ground Stud + Aux Battery)
add('battery_main',
    # Battery tray + main AGM case
    rbox((5.22, 8.82, 4.72), (7.68, 9.02, 7.28), 0.12, frame_black),
    rbox((5.32, 8.95, 4.82), (7.58, 10.88, 7.18), 0.16, frame_black),
    # Top cover lid with vent caps & hold-down strap
    rbox((5.28, 10.85, 4.78), (7.62, 11.12, 7.22), 0.16, gloss_black),
    box((5.30, 11.10, 5.88), (7.60, 11.20, 6.18), steel))

add('battery_pos_post',
    rod((6.95, 11.10, 5.40), (6.95, 11.46, 5.40), 0.16, zinc, 18),
    # Molded red flip-up positive terminal cover + positive feed cable routed cleanly into PDC
    rbox((6.62, 11.10, 5.08), (7.28, 11.48, 5.74), 0.08, red_cap),
    tube('tool', [(7.12, 11.20, 5.08), (7.42, 10.65, 3.60), (7.42, 10.25, 1.40), (7.15, 10.20, -0.10)], 0.10, red_cap, sides=12))

add('battery_neg_post',
    rod((5.85, 11.10, 5.40), (5.85, 11.46, 5.40), 0.16, zinc, 18),
    rbox((5.66, 11.14, 5.22), (6.04, 11.38, 5.58), 0.05, steel),
    # IBS (Intelligent Battery Sensor) block & negative ground cable
    rbox((5.62, 11.12, 5.58), (6.08, 11.34, 5.95), 0.04, black),
    tube('tool', [(5.85, 11.20, 5.95), (6.75, 10.95, 4.25), (7.55, 10.45, 2.85)], 0.10, rubber, sides=12))

add('battery_ground_stud',
    rod((7.65, 10.22, 2.80), (7.65, 10.42, 2.80), 0.22, steel, 18),
    bolt((7.65, 10.42, 2.80), (0, 1, 0), 0.14, 0.28, zinc))

add('battery_aux',
    # Lower Stop/Start auxiliary 12V AGM battery in under-tray cradle
    rbox((5.48, 7.50, 4.90), (7.22, 8.72, 6.40), 0.14, frame_black),
    rbox((5.45, 8.70, 4.88), (7.25, 8.86, 6.42), 0.12, gloss_black),
    rod((6.80, 8.85, 5.30), (6.80, 9.02, 5.30), 0.11, red_cap, 14),
    rod((5.90, 8.85, 5.30), (5.90, 9.02, 5.30), 0.11, zinc, 14))

# ---- 24. Underhood Power Distribution Center (PDC Fuse Box)
pdc_pieces = [
    rbox((4.62, 9.20, -2.78), (7.38, 10.52, 0.08), 0.16, black),
    # Ribbed snap-on cover lid with release latches
    rbox((4.56, 10.50, -2.84), (7.44, 10.92, 0.14), 0.18, gloss_black),
    *[box((4.80, 10.90, z - 0.05), (7.20, 10.96, z + 0.05), dark) for z in np.linspace(-2.5, -0.2, 6)],
    box((4.52, 10.30, -1.65), (4.62, 10.75, -1.15), plug_grey),
    box((7.38, 10.30, -1.65), (7.48, 10.75, -1.15), plug_grey),
]
add('pdc_box', pdc_pieces)

# ---- 25. Brake Master Cylinder / Reservoir omitted here (mapped to steering.glb)

# ---- 26. Windshield Washer Fluid Reservoir (passenger-front corner)
add('washer_reservoir',
    rbox((-7.38, 6.82, 4.82), (-5.62, 10.38, 6.58), 0.28, lens),
    # Blue fluid fill level inside lower half
    rbox((-7.28, 6.90, 4.92), (-5.72, 8.75, 6.48), 0.24, blue_cap),
    # Filler neck & blue flip-top cap
    rod((-6.50, 10.35, 5.70), (-6.50, 10.82, 5.70), 0.24, lens, 20),
    hex_cap(-6.50, 10.80, 5.70, 0.29, 0.20, blue_cap))

# ---- 27. Engine Bay Wiring Harness Looms
add('engine_wiring_harness',
    # Main corrugated harness trunk from PDC across cowl to ignition coils & sensors
    tube('tool', [(5.20, 10.20, -2.75), (3.85, 10.35, -3.25), (1.45, 10.45, -3.15), (0.65, 10.68, -2.65), (0.65, 10.68, 2.55)], 0.11, plug_black, sides=12),
    # Branch to alternator & front sensors
    tube('tool', [(0.65, 10.62, 2.45), (1.85, 9.85, 2.95), (2.55, 8.55, 2.95)], 0.08, plug_black, sides=10),
    # Branch from PDC forward along driver apron to headlamp/cooling fan
    tube('tool', [(6.20, 10.15, 0.08), (6.85, 10.15, 2.65), (6.65, 9.85, 4.85), (4.85, 9.45, 5.25)], 0.10, plug_black, sides=12))

os.makedirs(OUT, exist_ok=True)
finish(os.path.join(OUT, 'engine.glb'), groups['engine'])
