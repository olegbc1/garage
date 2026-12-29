// Tools used by the 2027 Ram 1500 Limited 4x4 jobs. Shared tools come from cars/shared/tools.js.
import known from '../../shared/tools.js';

const use = [
  'ratchet', 'torqueFt', 'flashlight', 'rags', 'glasses', 'gloves',
  'funnel', 'drainPan', 'fluidPump', 'chocks', 'tireGauge', 'towel',
];

export default {
  ...Object.fromEntries(use.map(id => [id, known[id]])),
  sockets: { name: 'Metric socket set' },
  socket13: { name: '13 mm socket' },
  lugSocket: { name: '22 mm lug nut socket' },
  hexBits: { name: 'Metric hex bit sockets' },
  squareDrive: { name: '3/8 in square drive extension' },
  oilDrainPan: { name: 'Drain pan, 10 qt or more' },
  filterWrench: { name: 'Oil filter wrench' },
  truckJack: { name: 'Floor jack (3 tons or more) or factory scissor jack' },
  fourStands: { name: '4 jack stands, 3 tons or more' },
  winchCrank: { name: 'Factory lug wrench and spare-winch extension tubes (under passenger seat)' },
  jumperCables: { name: 'Heavy-duty 12 V jumper cables or 12 V booster pack' },
  pressureWasher: { name: 'Car wash spray wand or garden hose' },
  whiteLithium: { name: 'Mopar Spray White Lithium Grease' },
};
