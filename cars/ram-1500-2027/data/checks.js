// Jobs with versions or diagnostic trees.
export default {
  flatTire: {
    ask: 'Which wheel is flat?',
    ends: {
      front: {
        name: 'Front wheel (lower control arm jack point)',
        part: 'wheelFront',
        procedures: ['enableAirSuspService', 'getSpareAndTools', 'changeFrontFlat', 'disableAirSuspService'],
      },
      rear: {
        name: 'Rear wheel (rear axle LCA bracket jack point)',
        part: 'wheelRear',
        procedures: ['enableAirSuspService', 'getSpareAndTools', 'changeRearFlat', 'disableAirSuspService'],
      },
    },
  },
};
