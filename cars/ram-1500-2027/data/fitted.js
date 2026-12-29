// Configurable factory options and aftermarket mod slots ("My car" switcher).
export default {
  tonneau: {
    name: 'Tri-fold tonneau cover',
    now: 'Factory tri-fold installed',
    options: { removed: 'Removed (open 6\'4" bed)' },
  },
  runningBoards: {
    name: 'Power deployable running boards',
    now: 'Stowed under rockers',
    options: { deployed: 'Deployed (service / wash position)' },
    poses: {
      deployed: [
        { parts: ['runningBoard'], move: [1.1, -1.0, 0] },
      ],
    },
  },
};
