# First-release acceptance gate

The first release must demonstrate:

- symmetry and strictly positive eigenvalue margins for every accepted input;
- exact endpoint recovery at interpolation parameters zero and one;
- positive definiteness throughout a sampled geodesic;
- distance identity, symmetry, and non-negativity within declared tolerances;
- affine-invariant distance stability under invertible congruence transforms;
- agreement with analytic diagonal-matrix reference cases;
- explicit divergence between affine-invariant and log-Euclidean results where expected;
- recorded condition number, numerical method, dtype, tolerances, and software version;
- canonical JSON whose digest is stable for identical declared inputs.

No estimator-accuracy, calibration, or safety claim belongs in this gate.
