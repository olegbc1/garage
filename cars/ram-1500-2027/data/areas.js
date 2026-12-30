// The places on the truck: camera defaults and lights. App units: 1 = 10 cm, [left, up, forward] from front axle center on ground.
export const areas = {
  car: { name: 'Truck', view: { from: [50.0, 36.0, 42.0], at: [0, 8.2, -21.0], wide: true }, light: { at: [0, 8.2, -21.0], turn: 0, reach: 32 } },
  bay: { name: 'Engine bay', view: { from: [0, 27.5, 14.5], at: [0, 9.2, 0.5], wide: true }, light: { at: [0, 9.2, 0.5], turn: 0, reach: 10 } },
  cabin: { name: 'Cab', view: { from: [-2.0, 17.5, -24.0], at: [-1.5, 10.5, -10.0], wide: true }, light: { at: [0, 10.5, -14.0], turn: 180, reach: 10 } },
  trunk: { name: '6\'4" Box & Rear', view: { from: [0, 25.0, -59.0], at: [0, 8.5, -42.0], wide: true }, light: { at: [0, 8.5, -42.0], turn: 180, reach: 12 } },
};

export const files = {
  base: { name: '22 in Night Edition wheels and tires', area: 'bay', model: 'model/base.glb.txt' },
  frame: { name: 'Ladder frame and steering skid', area: 'bay', model: 'model/frame.glb.txt' },
  frontCorner: { name: 'Front brakes, hubs and air struts', area: 'bay', model: 'model/front_corner.glb.txt' },
  rearCorner: { name: 'Rear brakes, hubs and air springs', area: 'trunk', model: 'model/rear_corner.glb.txt' },
  steering: { name: 'Steering rack and master cylinder', area: 'bay', model: 'model/steering.glb.txt' },
  underbody: { name: 'Crossmembers and skid plates', area: 'bay', model: 'model/underbody.glb.txt' },
  bodyMounts: { name: 'Cab and box mounts', area: 'cabin', model: 'model/body_mounts.glb.txt' },
  hitchSpare: { name: 'Hitch and spare wheel carrier', area: 'trunk', model: 'model/hitch_spare.glb.txt' },
  systems: { name: 'Fuel system, brake lines and chassis harness', area: 'bay', model: 'model/systems.glb.txt' },
  transmission: { name: '8HP75 transmission', area: 'bay', model: 'model/transmission.glb.txt' },
  driveline: { name: 'Axles, driveshafts and transfer case', area: 'bay', model: 'model/driveline.glb.txt' },
  exhaust: { name: 'Twin turbo downpipes and dual exhaust', area: 'bay', model: 'model/exhaust.glb.txt' },
  powertrain: { name: '3.0L Hurricane HO engine, cooling and batteries', area: 'bay', model: 'model/engine.glb.txt' },
  cabin: { name: 'dash, Uconnect, glove box, cabin filter and seats', area: 'cabin', model: 'model/cabin.glb.txt' },
  body: { name: 'outer body (Serrano-Green Metallic, Night Edition, 6\'4" box)', area: 'bay', model: 'model/body.glb.txt', shell: true },
};

export const first = ['base', 'body'];
