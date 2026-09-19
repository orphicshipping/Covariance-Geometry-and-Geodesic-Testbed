# Scope

## Owned here

- symmetric positive-definite matrix validation and conditioning diagnostics;
- declared Riemannian or log-domain metrics on SPD matrices;
- distances, geodesic interpolation, and metric-specific means;
- congruence-transform and coordinate-change checks;
- replayable numerical evidence with tolerance and provenance metadata.

## Not owned here

- Kalman filtering, smoothing, SLAM, or full Bayesian inference;
- proving that a reported covariance is calibrated against physical error;
- geometric paths on physical surfaces;
- controller stability or production acceptance decisions;
- hidden eigenvalue clipping or undocumented regularization.

## Stages

1. Analytic diagonal cases and randomized SPD property tests.
2. Affine-invariant and log-Euclidean comparison with conditioning sweeps.
3. Replay of public or user-recorded sensor covariance sequences.
4. Only then: interfaces for downstream estimators or evidence systems.
