# Uncertainty Geometry

**Compare covariance matrices and interpolate between them using a declared matrix geometry.**

| NET micro-tool | Identity and scope |
| --- | --- |
| User-facing name | **Uncertainty Geometry** |
| Proposed NET operation family | `uncertainty.geometry` |
| Implementation repository | `Covariance-Geometry-and-Geodesic-Testbed` |
| Existing import and CLI module | `covariance_geometry` |
| Current boundary | Affine-invariant distance and sampled geodesics between strictly SPD matrices |

`uncertainty.geometry` is the agreed NET-facing name, not a newly installed
command. Use the existing JSON and Python interfaces below. This tool handles
covariance-matrix geometry; **Sensitivity** handles Jacobian-based covariance
propagation and **Calibration** handles measurement calibration. Singular,
unknown or invalid covariance is not silently converted to an SPD input.

NET owns session composition and dispatch; this provider retains its numerical
metric and validation rules. Evidence, operation specifications, execution
attempts and verification records remain distinct. Repository URLs, imports,
request/result contracts, digests and licence terms are unchanged.

## Organization

**Notation Systems Inc** is a scientific computing and systems engineering company developing computational instruments, software, and interactive environments for understanding and building physical and virtual systems.

Its development direction connects measurement, state estimation and sensor fusion, scientific modelling, simulation, and execution, from materials and machines to interactive worlds.

As the parent organization, it operates through three divisions:

| Division | Focus |
| --- | --- |
| **Notations Gaming** | Games, graphics, world building, interactive environments, and gameplay simulation |
| **Notations Manufacturing** | Design, machinery integration, process development, fabrication, and production systems |
| **Notations Laboratories** | Research and experimental validation in scientific computing, measurement, physics and chemistry modelling, materials, and simulation |

**Repository role:** **Notations Laboratories**. Uncertainty Geometry computes affine-invariant distances and sampled geodesics between strictly positive-definite covariance matrices. It supplies a bounded numerical primitive for uncertainty geometry in scientific modelling and simulation. Physical use requires an appropriate model, calibration lineage, uncertainty assessment, and validation; this provider does not itself perform sensor fusion or establish estimator accuracy.

**Status: bounded executable reference.** Computes affine-invariant Riemannian distance and sampled geodesics between explicitly declared symmetric positive-definite (SPD) covariance matrices. It does not establish calibration, estimator quality, physical accuracy or permission to admit a state estimate.

[Notations Engineering Terminal (CIW)](https://github.com/giasonpooni/Notations-Engineering-Terminal) · [Stack map](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/main/docs/STACK.md) · [Component boundary](docs/STACK_ROLE.md) · [Numerical contract](docs/SCOPE.md)

For SPD matrices A and B, the implemented formulas are:

```text
C = A^(-1/2) B A^(-1/2)
d(A,B) = sqrt(sum(log(eigenvalues(C))^2))
P(t) = A^(1/2) C^t A^(1/2),  0 <= t <= 1
```

All matrix powers use symmetric eigendecomposition with NumPy **2.4.3** and binary64 arithmetic. Inputs require exact symmetry and strict eigenvalue margins. No input projection, eigenvalue clipping or regularization is offered. Bounded averaging of computed roundoff asymmetry is explicitly recorded.

```mermaid
flowchart LR
I[Declared matrices, metric, coordinates and settings] --> V[SPD and condition checks]
V --> G[Affine-invariant distance and geodesic]
G --> C[Endpoints, constant speed and log-determinant checks]
C --> R[Retained request, numerical evidence and artifact digest]
```

## Run

Requires Python 3.11 or newer.

```sh
python -m pip install .
python -m covariance_geometry < examples/request.json
```

The example has distance `sqrt(2) * log(4)` and midpoint `diag(2,8)`. The CLI reads one bounded JSON request and emits one finite JSON result. Refusals exit with code 2 and a JSON diagnostic on stderr.

```python
import json
from covariance_geometry import run, validate_request, validate_result

request = json.load(open("examples/request.json", encoding="utf-8"))
validate_request(request)
result = run(request)
validate_result(result)
```

Results retain the original request, eigenvalues and margins, conditioning, residuals and budgets, roundoff handling, and a canonical SHA-256 digest. The digest identifies content; it does not authenticate a producer. `validate_result` recomputes the same algorithm and exact artifact on the current runtime. Identical bits across different BLAS implementations are not promised.

## Verification

```sh
python -m pip install "numpy==2.4.3" "setuptools>=77" wheel
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/check_installed.py
```

On PowerShell, set `$env:PYTHONPATH='src'` for source tests. The installed-wheel gate builds the package and reruns numerical and CLI tests outside the source tree. Tests include analytic diagonal and rotated commuting cases, nonorthogonal congruence invariance, the independent midpoint relation `X A^-1 X = B`, reversal, endpoint and constant-speed checks, strict refusals and resealed artifact tampering. CI runs those checks on Linux and Windows.

This provider is available to an explicit adapter in **Notations Engineering Terminal**, the existing CIW workbench; it does not itself create a workbench session, perform sensor fusion or admit evidence.

The metric is documented by [Geomstats' affine SPD metric](https://geomstats.github.io/api/geomstats.geometry.html#geomstats.geometry.spd_matrices.SPDAffineMetric). See also [NumPy's symmetric eigensolver](https://numpy.org/doc/2.4/reference/generated/numpy.linalg.eigh.html).

MIT. See [LICENSE](LICENSE).
