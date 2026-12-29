# 2027 Ram 1500 Limited Crew Cab 6'4" Box 4x4 (3.0L Hurricane HO)

Configuration modeled: **2027 Ram 1500 Limited Crew Cab 4x4, 6'4" cargo box, 3.0L I6 Hurricane HO Twin Turbo (540 hp, Stop/Start dual 12 V battery), 8HP75 8-speed automatic, 48-11 Active On-Demand 4WD Auto transfer case, 215 mm front axle, 3.92 High-Torque electronic locking rear axle, 4-Corner Active-Level Air Suspension + Off-Road Group (steering gear, transfer case, and fuel tank skid plates, Extra-HD shocks, 20 in full-size spare), Night Edition (Serrano-Green Metallic, body-color bumpers, black grille/badges/tips, 22 x 9.0 in black wheels on 285/45R22XL Falken AT tires), 33-gallon fuel tank, dual-pane panoramic sunroof, power deployable running boards, black power-fold trailer-tow mirrors, tri-fold tonneau cover, Multi-Function Tailgate, and sealed full-LED exterior lighting.**

**No LiDAR scan yet:** outer dimensions are published 2027 Crew Cab 6'4" specifications, and shapes/internal part placements are procedural estimates built in Python with `bpy`. Nothing has been measured on the physical truck yet.

## Build the 3D files

From the repository root with Python 3.11 + `bpy`, `numpy`, and `pillow`:

    python3 car-src/ram-1500-2027/build.py /tmp/ram27 --pictures
    python3 car-src/ram-1500-2027/chassis.py /tmp/ram27
    python3 car-src/ram-1500-2027/powertrain.py /tmp/ram27
    node scripts/put-model.mjs ram-1500-2027 base /tmp/ram27/wheels.glb
    for f in body chassis powertrain cabin; do
      node scripts/put-model.mjs ram-1500-2027 $f /tmp/ram27/$f.glb
    done

## Sources

| Value | Source |
|---|---|
| Length 241.8 in (614.2 cm), wheelbase 153.5 in (389.9 cm), width w/o mirrors 82.1 in (208.5 cm), height 77.5 in (196.9 cm), track 68.5 / 68.1 in | Published 2027 Ram 1500 Crew Cab 6'4" Box 4x4 specifications (JD Power / Ram / Driving.ca) |
| Trim, options, 22x9.0 wheels, 285/45R22XL Falken AT tires, 3.0L Hurricane HO, 8HP75, 3.92 e-locker, 4-Corner Air Suspension, Off-Road Group skids, 33-gal tank, Night Edition, N95+Bio cabin filter | Factory build configuration (no VIN or personal data committed) |
| Fluids, capacities, 3.0L HO SAE 0W-40 MS-A0921 (7.5 qt), dual OAT MS.90032 coolant circuits (16.17 qt engine + 4.33 qt intercooler), Mobil Fluid LT (48-11), SAE 75W-85 front axle, C235 75W-140 vs RB260 75W-90 rear axle, DOT 3 2-year brake fluid, 3.0L electronic oil level refresh, 4-level Off-Road Air Suspension Service Mode, EPB Brake Service Mode, jack points, lug nut torque 130 ft-lb (176 N·m) M14 x 1.50 22 mm, N95+Bio cabin filter, J-hook wipers, power running board service, emergency capless funnel | Official 2027 Ram 1500 Owner's Manual (`106018_27_DT_OM_EN_USC_DIGITAL_E2.pdf`, Mopar) |
| 3.0L Hurricane oil drain plug 20 ft-lb (27 N·m), 13 mm socket, Mopar filter `68466307AB` | Marked `*` / `?` (`check`): cross-referenced from 2025-2026 DT Hurricane specs; confirm against Stellantis TechAuthority 2027 factory service manual |

## What is estimated or unconfirmed

- All 3D meshes are procedural estimates without a LiDAR scan. Scan the truck with Scaniverse (iPhone Pro, Mesh -> GLB) and align with `car-src/tools/scan.py` to refine exact clearances, underhood component coordinates, and underbody bracket positions.
- Fastener torques not printed in the 2027 Owner's Manual (axle/transfer-case plugs, skid plate bolts, brake caliper/adapter bolts, spark plugs, suspension hardware) are intentionally omitted or marked `No value given. Snug, by hand` / `check` until pulled from Stellantis TechAuthority.
- Rear axle fluid viscosity depends on whether the physical axle tag is C235 (75W-140 MS-8985) or RB260 (75W-90 MS-A0160); both are listed and marked `*`.
