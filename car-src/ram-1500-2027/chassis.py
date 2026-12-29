"""Builds chassis.glb for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4:
153.5 in wheelbase ladder frame, 4-Corner Active-Level Air Suspension + Off-Road Group Extra-HD shocks,
Off-Road Group skid plates (steering gear, transfer case, 33-gal fuel tank), front tow hooks,
front & rear disc brakes + Electric Park Brake actuators, 33-gal fuel tank + capless filler,
Class IV receiver hitch, and under-bed 20 in full-size aluminum spare wheel + winch.
Run from repo folder: python3 car-src/ram-1500-2027/chassis.py OUT_FOLDER"""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
REAR = 9.98 - LENGTH                                         # -51.44
AXLE = -BASE                                                 # -38.99
REAR_END = REAR + 2.0                                        # -49.44

start('chassis')

# ---- 153.5 in wheelbase boxed ladder frame rails + crossmembers
rail_path = [
    (4.35, 5.2, 8.6), (4.35, 5.1, 3.0), (4.35, 4.9, 0.0), (4.65, 4.6, -4.5),
    (5.05, 4.5, -10.0), (5.05, 4.5, -27.0), (4.85, 5.3, -31.5),
    (4.65, 6.4, AXLE + 2.5), (4.65, 6.8, AXLE), (4.65, 6.4, AXLE - 2.5),
    (4.65, 6.1, REAR_END),
]
left_rail = beam(rail_path, .85, 1.55, frame_black, along='z')
right_rail = beam([(-x, y, z) for x, y, z in rail_path], .85, 1.55, frame_black, along='z')
crossmembers = [
    box((-4.7, 4.6, 7.6), (4.7, 5.7, 8.5), frame_black),        # front crossmember
    box((-4.7, 4.1, -1.6), (4.7, 4.9, -.4), frame_black),       # front suspension crossmember
    box((-5.2, 3.85, -12.6), (5.2, 4.55, -11.4), frame_black),  # transmission crossmember
    box((-5.2, 4.1, -24.0), (5.2, 4.85, -22.9), frame_black),   # mid frame crossmember
    box((-4.9, 5.8, AXLE + 4.0), (4.9, 6.6, AXLE + 5.0), frame_black),
    box((-4.9, 5.8, AXLE - 4.2), (4.9, 6.6, AXLE - 3.2), frame_black),
    box((-4.9, 5.6, REAR_END), (4.9, 6.6, REAR_END + .9), frame_black),
]
put('frame', left_rail, right_rail, *crossmembers)

# ---- Front & rear jack lifting points (2027 OM p. 291)
# Front: rear portion of front lower control arm; Rear: rear axle lower control arm bracket
put('jack_point_front',
    box((4.4, 3.35, -1.65), (5.65, 3.85, -.75), yellow_cap), twin=True)
put('jack_point_rear',
    box((5.1, 3.25, AXLE - .65), (6.05, 3.85, AXLE + .55), yellow_cap), twin=True)

# ---- Front SLA suspension + 4-Corner Active-Level Air Suspension Strut (Off-Road Group Extra-HD damper)
put('front_lca',
    beam([(4.1, 3.7, 1.3), (7.1, 3.8, .2)], .55, .42, cast, along='z'),
    beam([(4.1, 3.7, -1.4), (7.1, 3.8, -.2)], .55, .42, cast, along='z'),
    box((6.5, 3.55, -.55), (7.45, 4.05, .55), cast), twin=True)
put('front_uca',
    beam([(4.8, 7.2, 1.1), (6.8, 7.1, .0)], .28, .24, frame_black, along='z'),
    beam([(4.8, 7.2, -1.2), (6.8, 7.1, .0)], .28, .24, frame_black, along='z'), twin=True)
put('front_knuckle',
    box((6.85, 3.6, -.65), (7.75, 7.15, .65), aluminum),
    rod((7.6, TIRE, 0), (8.25, TIRE, 0), .85, steel, 24), twin=True)
put('air_strut_front',
    rod((5.65, 3.95, 0), (5.25, 5.4, 0), .32, steel, 20),                # Extra-HD lower damper body
    rod((5.25, 5.3, 0), (5.05, 7.65, 0), .68, air_bag_rubber, 28),       # air spring bellows
    rod((5.05, 7.65, 0), (5.0, 8.05, 0), .75, frame_black, 24),          # top mount hat
    rod((5.0, 8.05, 0), (4.85, 8.45, 0), .12, copper, 12),               # air line fitting
    twin=True)

# ---- Rear 5-link suspension + 4-Corner Air Spring + Extra-HD Rear Shock
put('rear_air_spring',
    rod((5.45, 4.45, AXLE), (5.45, 4.75, AXLE), .78, aluminum, 28),      # lower piston
    rod((5.45, 4.75, AXLE), (5.45, 7.15, AXLE), .86, air_bag_rubber, 28), # rear air spring bag
    rod((5.45, 7.15, AXLE), (5.45, 7.45, AXLE), .82, frame_black, 24),   # upper seat
    twin=True)
put('rear_shock',
    rod((6.05, 3.8, AXLE + 1.1), (5.95, 5.7, AXLE + 1.8), .26, frame_black, 18),
    rod((5.95, 5.7, AXLE + 1.8), (5.85, 7.25, AXLE + 2.3), .22, steel, 16), twin=True)
put('rear_control_arms',
    rod((5.2, 4.2, AXLE + 5.8), (5.55, 3.7, AXLE + .2), .22, frame_black, 14),  # lower link
    rod((4.9, 5.6, AXLE + 4.4), (5.05, 5.2, AXLE + .3), .17, frame_black, 14),  # upper link
    twin=True)
put('air_compressor',
    box((3.2, 4.3, -29.8), (4.7, 5.4, -27.2), frame_black),              # compressor & valve block
    rod((-3.2, 4.85, -31.5), (-3.2, 4.85, -26.5), .68, aluminum, 24))    # closed-loop nitrogen/air reservoir tank

# ---- Front & Rear Disc Brakes + Electric Park Brake (EPB) Actuators
put('front_rotor',
    lathe([(1.05, 7.82), (1.89, 7.82), (1.89, 8.12), (1.05, 8.12)], TIRE, 0, cast, 48),
    lathe([(.55, 8.12), (1.05, 8.12), (1.05, 8.38), (.55, 8.38)], TIRE, 0, steel, 36), twin=True)
put('front_caliper',
    box((7.25, TIRE - .95, -1.95), (8.22, TIRE + .95, -.85), cast), twin=True)
put('rear_rotor',
    lathe([(1.05, 7.78), (1.87, 7.78), (1.87, 8.02), (1.05, 8.02)], TIRE, AXLE, cast, 48),
    lathe([(.55, 8.02), (1.05, 8.02), (1.05, 8.28), (.55, 8.28)], TIRE, AXLE, steel, 36), twin=True)
put('rear_caliper',
    box((7.25, TIRE - .85, AXLE + .85), (8.18, TIRE + .85, AXLE + 1.85), cast), twin=True)
put('epb_actuator',
    rod((7.15, TIRE + .15, AXLE + 1.35), (6.55, TIRE + .15, AXLE + 1.35), .32, plug_black, 18), twin=True)

# ---- Off-Road Group Skid Plates + Front Tow Hooks
put('skid_steering',
    prism([(4.8, 3.85), (6.8, 4.4), (6.8, 4.55), (4.8, 4.0), (1.8, 3.7), (1.8, 3.55)], 'x', -4.2, 4.2, skid_steel))
put('skid_transfer_case',
    box((-3.8, 3.35, -20.8), (4.2, 3.52, -14.2), skid_steel))
put('skid_fuel_tank',
    box((.6, 3.52, -33.2), (4.6, 3.70, -15.5), skid_steel))
put('tow_hook',
    tube('tool', [(4.5, 4.4, 7.6), (4.5, 4.4, 9.1), (5.3, 4.4, 9.35), (5.6, 4.4, 8.6), (4.9, 4.4, 7.9)], .18, gloss_black, sides=14),
    twin=True)

# ---- 33-Gallon Fuel Tank + Capless Filler Neck (driver side, long 6'4" WB)
put('fuel_tank',
    box((.75, 3.82, -32.8), (4.45, 6.75, -15.8), black),
    tube('tool', [(4.35, 6.3, -30.5), (7.5, 7.2, -30.7), (8.7, 8.5, -30.9), (9.3, 10.6, -31.8)], .28, black, sides=16))

# ---- Class IV Receiver Hitch + Under-Bed 20 in Full-Size Aluminum Spare Wheel & Winch
put('hitch_receiver',
    box((-4.9, 4.75, REAR_END - .4), (4.9, 5.45, REAR_END + .35), frame_black),
    box((-.42, 4.15, REAR_END - 1.1), (.42, 4.95, REAR_END + .1), frame_black),
    box((-2.2, 4.65, REAR_END - .55), (-1.45, 5.15, REAR_END - .1), plug_black))    # 7-pin / 12-way connector
put('spare_winch',
    box((-.9, 6.0, AXLE - 6.8), (.9, 6.7, AXLE - 5.2), steel),
    rod((0, 6.35, AXLE - 6.8), (0, 6.55, REAR + .4), .14, steel, 12))               # crank guide tube
# 20 in full-size spare mounted horizontally under rear bed
sp_z, sp_y = AXLE - 6.0, 4.45
sp_r_rim, sp_r_tire = 2.54, 4.02
put('spare_tire',
    tube('tool', [(0, sp_y - 1.2, sp_z), (0, sp_y + 1.2, sp_z)], sp_r_tire, rubber, sides=36, bend=False),
    tube('tool', [(0, sp_y - 1.25, sp_z), (0, sp_y + 1.25, sp_z)], sp_r_rim, aluminum, sides=28, bend=False))

os.makedirs(OUT, exist_ok=True)
finish(os.path.join(OUT, 'chassis.glb'), groups['chassis'])
