# Covariance Geometry and Geodesic Testbed

Research scaffold for treating symmetric positive-definite covariance matrices as
geometric objects rather than interchangeable arrays of numbers.

**Status: planned.** The repository currently defines testable claims and an
evidence contract; it does not yet provide a covariance-processing library.

## Research question

Which interpolation, distance, and transport choices preserve positive definiteness,
respect coordinate changes, and make uncertainty comparisons reproducible?

## First release

The first implementation milestone will:

1. validate and condition 2-by-2 and 3-by-3 SPD inputs without silently repairing them;
2. implement affine-invariant distance and geodesic interpolation;
3. implement a log-Euclidean baseline and clearly distinguish the two metrics;
4. test endpoint, symmetry, positive-definiteness, and congruence-invariance properties;
5. emit deterministic records containing eigenvalue margins, conditioning, metric
   declaration, tolerances, checks, and artifact digest.

The acceptance gate is specified in
[docs/FIRST-RELEASE.md](docs/FIRST-RELEASE.md).

## Portfolio role

This project owns geometry on SPD covariance matrices. It does not own sensor-fusion
filters, state estimators, geodesics on physical surfaces, or stability certificates.
Its natural physical-data pilot is replaying covariance sequences from calibrated
IMU, vision, or metrology observations and auditing how metric choice changes the
interpolated uncertainty—not claiming improved estimation before that comparison is
measured.

It is independent of the surface-geometry chain formed by the
[Flat-Torus Geodesic Reference](https://github.com/giasonpooni/Flat-Torus-Geodesic-Reference),
[Curved-Surface Geodesic Sensitivity](https://github.com/giasonpooni/Curved-Surface-Geodesic-Sensitivity-Runtime),
and [Intrinsic Surface Geodesics Testbed](https://github.com/giasonpooni/Intrinsic-Surface-Geodesics-Testbed).
Its future connection to the [Construction State Estimator](https://github.com/giasonpooni/Construction-State-Estimator-for-BIM)
must be through versioned covariance artifacts, not shared internal state.

## Scaffold validation

```bash
python -m unittest discover -s tests -v
```

See [docs/SCOPE.md](docs/SCOPE.md) for ownership and staged implementation.

## License

MIT.
