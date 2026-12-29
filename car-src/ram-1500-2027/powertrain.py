"""Builds powertrain.glb and cabin.glb for the 2027 Ram 1500 Limited Crew Cab 6'4" 4x4:
- 3.0L I6 Hurricane HO Twin Turbo (inline-6, twin turbos, top-mount water-to-air intercooler, 6 coil packs,
  240A alternator, dual OAT cooling reservoirs: engine + intercooler, clamp-fastened 3.0L HO air filter,
  Stop/Start dual 12V battery system, PDC fuse box, brake & washer reservoirs)
- 8HP75 8-speed automatic transmission, 48-11 Active On-Demand transfer case (4WD Auto),
  215mm front axle, 3.92 High-Torque rear axle with Electronic Locker, dual exhaust with Night Edition black tips
- Cabin interior service points: 14.4 in Uconnect 5 screen, 12 in cluster, glove box + tether + N95+Bio cabin air filter,
  front bucket seats + under-passenger-seat jack/tool/capless-funnel access cover, 60/40 rear seats.
Run from repo folder: python3 car-src/ram-1500-2027/powertrain.py OUT_FOLDER"""
from shapes import *  # noqa: F403

OUT = sys.argv[1]
REAR = 9.98 - LENGTH                                         # -51.44
AXLE = -BASE                                                 # -38.99

# =====================================================================
# POWERTRAIN + ENGINE BAY + DRIVELINE + EXHAUST
# =====================================================================
start('powertrain')

# ---- 3.0L I6 Hurricane HO Twin Turbo (long inline-6 along centerline z = -3.4 to +3.4)
put('engine_block',
    box((-1.35, 5.4, -3.3), (1.35, 9.2, 3.3), aluminum),                 # die-cast aluminum I6 block
    box((-1.55, 9.2, -3.2), (1.55, 10.65, 3.2), gloss_black),            # DOHC valve cover & acoustic cover
    box((-1.2, 10.65, -2.5), (1.2, 10.95, 2.2), black))                  # Hurricane HO engine cover
put('oil_fill_cap',
    rod((.85, 10.75, 1.8), (.85, 11.25, 1.8), .34, yellow_cap, 24))      # 0W-40 MS-A0921 oil fill cap (OM p. 307 #3)
put('oil_pan',
    box((-1.4, 4.15, -3.0), (1.4, 5.4, 2.8), frame_black))
put('oil_drain_plug',
    bolt((0, 4.15, -2.2), (0, -1, 0), .16, .22, zinc))
put('oil_filter',
    rod((1.55, 4.65, .6), (1.55, 5.75, .6), .44, blue_cap, 24))          # spin-on Mopar oil filter
# 6 inline ignition coils + spark plugs under cover
put('ignition_coils',
    *[box((-.45, 10.55, z - .24), (.45, 10.92, z + .24), plug_black) for z in np.linspace(-2.4, 2.4, 6)])
# Twin low-inertia turbochargers (passenger side of I6: x < 0, feeding cylinders 1-3 and 4-6)
put('turbo_front',
    rod((-2.35, 7.6, 1.45), (-2.35, 7.6, 2.15), .62, cast, 22),
    rod((-2.35, 7.6, .85), (-2.35, 7.6, 1.45), .58, aluminum, 22))
put('turbo_rear',
    rod((-2.35, 7.45, -1.65), (-2.35, 7.45, -.95), .62, cast, 22),
    rod((-2.35, 7.45, -2.25), (-2.35, 7.45, -1.65), .58, aluminum, 22))
# Engine-mounted water-to-air Charge Air Cooler (intercooler) + charge pipes
put('intercooler_cac',
    box((1.35, 8.6, -2.4), (3.1, 10.35, 2.4), aluminum),
    tube('tool', [(-2.35, 8.1, 1.15), (-1.4, 9.8, 3.6), (1.8, 9.6, 3.4), (2.2, 9.4, 2.4)], .30, black, sides=16))
# Front accessory drive: 240A alternator + serpentine belt
put('alternator_240a',
    rod((2.35, 8.0, 2.9), (2.35, 8.0, 3.95), .62, aluminum, 24))
put('accessory_belt',
    tube('tool', [(0, 6.2, 3.65), (2.35, 8.0, 3.65), (1.2, 8.8, 3.65), (-1.7, 7.8, 3.65), (0, 6.2, 3.65)], .10, rubber, sides=12, bend=False))

# ---- 3.0L HO Engine Air Cleaner Filter (passenger front corner, clamp-fastened per OM p. 307 #6 & p. 315-316)
put('air_filter_box',
    box((-7.4, 8.8, 1.0), (-4.4, 11.4, 4.4), black),
    tube('tool', [(-4.4, 10.1, 2.6), (-3.1, 9.5, 2.2), (-2.4, 8.2, 1.8)], .42, black, sides=18))
put('air_filter',
    rod((-5.9, 9.3, 2.7), (-5.9, 11.1, 2.7), .92, filter_paper, 28))
put('air_filter_clamp',
    rod((-4.5, 10.1, 2.6), (-4.3, 10.1, 2.6), .48, zinc, 22))

# ---- Dual OAT Cooling System (Engine Radiator + Engine Coolant Reservoir + Dedicated Intercooler Coolant Reservoir, OM p. 307 #1 & #2)
put('radiator',
    box((-5.6, 5.2, 5.4), (5.6, 10.6, 6.2), aluminum),
    box((-5.8, 5.1, 5.3), (-5.4, 10.7, 6.3), black),
    box((5.4, 5.1, 5.3), (5.8, 10.7, 6.3), black))
put('coolant_reservoir',
    box((4.4, 9.4, .5), (6.5, 11.2, 2.6), coolant_purple),              # Engine coolant bottle (16.17 qt circuit)
    rod((5.45, 11.2, 1.55), (5.45, 11.55, 1.55), .32, black, 20))
put('intercooler_reservoir',
    box((4.5, 9.5, 3.0), (6.3, 11.0, 4.6), coolant_purple),              # Dedicated intercooler coolant bottle (4.33 qt circuit)
    rod((5.4, 11.0, 3.8), (5.4, 11.35, 3.8), .28, black, 20))

# ---- Stop/Start Dual 12V Battery System + PDC + Brake & Washer Reservoirs (OM p. 307 #4, #5, #7, #8)
put('battery_main',
    box((5.3, 8.9, 4.8), (7.6, 11.1, 7.2), frame_black))                 # 700A main 12V battery behind driver headlamp
put('battery_pos_post',
    rod((6.95, 11.1, 5.4), (6.95, 11.45, 5.4), .16, red_cap, 16),
    box((6.65, 11.1, 5.1), (7.25, 11.45, 5.7), red_cap))
put('battery_neg_post',
    rod((5.85, 11.1, 5.4), (5.85, 11.45, 5.4), .16, zinc, 16))
put('battery_ground_stud',
    bolt((7.65, 10.4, 2.8), (0, 1, 0), .14, .28, zinc))                  # dedicated unpainted jump-start ground point
put('battery_aux',
    box((5.5, 7.5, 4.9), (7.2, 8.85, 6.4), frame_black))                 # Stop/Start auxiliary 12V battery
put('pdc_box',
    box((4.6, 9.2, -2.8), (7.4, 10.9, .1), black))                       # Underhood Power Distribution Center
put('brake_reservoir',
    box((3.2, 10.3, -3.7), (4.6, 11.55, -2.4), lens),                    # DOT 3 brake fluid master cylinder reservoir
    rod((3.9, 11.55, -3.05), (3.9, 11.82, -3.05), .28, yellow_cap, 20))
put('washer_reservoir',
    box((-7.4, 6.8, 4.8), (-5.6, 10.4, 6.6), lens),
    rod((-6.5, 10.4, 5.7), (-6.5, 10.95, 5.7), .28, blue_cap, 20))

# ---- 8HP75 8-Speed Auto Transmission + 48-11 Active On-Demand Transfer Case (4WD Auto)
put('transmission',
    tube('tool', [(0, 5.7, -3.3), (0, 5.5, -5.8), (0, 5.3, -11.5), (0, 5.2, -13.2)], [1.75, 1.45, 1.15, .95], aluminum, sides=22),
    box((-1.35, 3.85, -10.8), (1.35, 4.65, -5.6), black))                # 8HP75 composite pan w/ integrated filter
put('transfer_case',
    box((-1.3, 4.1, -18.5), (2.4, 6.4, -13.4), aluminum),                # BorgWarner 48-11 Active On-Demand
    rod((1.7, 5.0, -14.2), (1.7, 5.0, -13.2), .45, aluminum, 18))        # front output yoke
put('tcase_fill_plug',
    bolt((-.2, 5.3, -18.5), (0, 0, -1), .16, .2, zinc))
put('tcase_drain_plug',
    bolt((-.2, 4.35, -18.5), (0, 0, -1), .16, .2, zinc))

# ---- Driveshafts + 215mm Front Axle + 3.92 High-Torque Electronic Locking Rear Axle
put('driveshaft_front',
    rod((1.7, 4.9, -13.2), (1.8, 4.0, -.6), .28, steel, 18))
put('driveshaft_rear',
    rod((0, 5.1, -18.5), (0, 4.05, AXLE + 1.8), .44, aluminum, 22))
put('front_axle',
    box((.8, 3.25, -1.1), (3.1, 4.9, 1.1), aluminum),                    # 215mm front differential
    rod((-6.8, TIRE, 0), (.9, TIRE, 0), .24, steel, 16),                 # passenger CV axle
    rod((3.0, TIRE, 0), (6.8, TIRE, 0), .24, steel, 16))                 # driver CV axle
put('front_axle_fill',
    bolt((1.9, 4.25, 1.1), (0, 0, 1), .15, .2, zinc))
put('front_axle_drain',
    bolt((1.9, 3.25, .1), (0, -1, 0), .15, .2, zinc))

put('rear_axle',
    rod((-7.4, TIRE, AXLE), (7.4, TIRE, AXLE), .48, frame_black, 24),    # axle tubes
    rod((0, TIRE, AXLE - 1.55), (0, TIRE, AXLE + 1.65), 1.48, frame_black, 28))  # High-Torque 3.92 diff pumpkin
put('rear_axle_fill',
    bolt((0, TIRE + .2, AXLE - 1.55), (0, 0, -1), .16, .2, zinc))
put('rear_axle_drain',
    bolt((0, TIRE - 1.50, AXLE - .2), (0, -1, 0), .16, .2, zinc))
put('elocker_actuator',
    box((1.25, TIRE + .75, AXLE - .75), (2.15, TIRE + 1.45, AXLE + .55), plug_black))

# ---- Dual Exhaust with Night Edition Black Tips
put('exhaust_dual',
    tube('tool', [(-2.35, 7.1, 1.0), (-2.5, 4.4, -3.8), (-2.1, 4.1, -12.5), (-1.8, 4.2, -23.0)], .32, rust, sides=16),
    box((-2.8, 3.85, -31.5), (-.5, 5.45, -23.0), rust),                  # muffler
    tube('tool', [(-1.6, 4.5, -31.5), (-3.8, 5.2, AXLE + 2.0), (-6.4, 5.8, AXLE - 2.0), (-6.5, 4.9, REAR + 1.5)], .30, rust, sides=16),
    tube('tool', [(-1.1, 4.5, -31.5), (3.8, 5.2, AXLE + 2.0), (6.4, 5.8, AXLE - 2.0), (6.5, 4.9, REAR + 1.5)], .30, rust, sides=16),
    rod((-6.5, 4.9, REAR + 1.6), (-6.5, 4.9, REAR + .05), .56, gloss_black, 24),   # Night Edition black tip R
    rod((6.5, 4.9, REAR + 1.6), (6.5, 4.9, REAR + .05), .56, gloss_black, 24))     # Night Edition black tip L

os.makedirs(OUT, exist_ok=True)
finish(os.path.join(OUT, 'powertrain.glb'), groups['powertrain'])

# =====================================================================
# CABIN (Uconnect 14.4", Cluster, Glove Box + N95+Bio Cabin Filter, Seats, Jack & Funnel Access)
# =====================================================================
start('cabin')

put('dash',
    box((-8.3, 9.6, -9.2), (8.3, 13.45, -5.0), ebony_leather),
    box((-1.6, 7.2, -18.5), (1.6, 10.6, -8.5), ebony_leather))           # full-length premium floor console
put('uconnect_screen',
    box((-1.15, 10.55, -9.42), (1.15, 13.25, -9.12), gloss_black))       # 14.4 in vertical Uconnect 5 touchscreen
put('cluster_screen',
    box((2.4, 11.7, -9.35), (5.8, 13.15, -9.05), gloss_black))           # 12 in TFT digital cluster (oil level readout)
put('steering_wheel',
    rod((4.1, 11.8, -9.1), (4.1, 12.45, -11.3), .26, black, 18),
    tube('tool', [(4.1 + 1.75 * math.cos(a), 12.45 + 1.75 * math.sin(a), -11.45) for a in np.linspace(0, 2 * math.pi, 32)], .16, ebony_leather, sides=12, bend=False))

# Glove box + tension tether + N95+Bio cabin air filter behind it (OM p. 316-318)
put('glove_box',
    box((-7.4, 9.75, -9.45), (-3.1, 11.95, -8.95), ebony_leather))
put('glove_box_tether',
    rod((-7.45, 11.1, -9.15), (-7.45, 11.1, -7.75), .07, black, 10))
put('cabin_filter_cover',
    box((-6.9, 10.35, -7.95), (-4.0, 10.85, -7.65), black))
put('cabin_filter',
    box((-6.8, 10.38, -7.6), (-4.1, 10.82, -5.8), filter_paper))         # N95+Bio HVAC cabin filter

# Front quilted leather bucket seats (Black / Ebony Red) + Under-passenger-seat Jack & Capless Funnel Access
put('seat_front',
    box((2.1, 7.2, -17.6), (6.5, 9.1, -12.6), ebony_leather),            # driver cushion
    box((2.1, 9.1, -18.2), (6.5, 14.8, -16.8), ebony_red),               # driver backrest
    box((-6.5, 7.2, -17.6), (-2.1, 9.1, -12.6), ebony_leather),          # passenger cushion
    box((-6.5, 9.1, -18.2), (-2.1, 14.8, -16.8), ebony_red))             # passenger backrest
put('jack_access_cover',
    box((-6.8, 6.75, -16.8), (-6.35, 7.85, -13.2), black))               # side cover on front passenger seat (OM p. 289)
put('emergency_funnel',
    tube('tool', [(-4.8, 7.05, -14.8), (-4.8, 7.05, -13.6), (-4.8, 7.05, -13.0)], [.34, .14, .10], plug_grey, sides=16, bend=False))
put('seat_rear',
    box((-7.4, 7.8, -26.8), (7.4, 9.4, -21.8), ebony_leather),           # 60/40 folding split recline rear seat
    box((-7.4, 9.4, -27.4), (7.4, 15.0, -26.0), ebony_red))

finish(os.path.join(OUT, 'cabin.glb'), groups['cabin'])
