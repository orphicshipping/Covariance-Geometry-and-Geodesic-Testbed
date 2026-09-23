# Covariance geometry in the instrumentation stack

Notation Systems develops computational instrumentation and evidence infrastructure. This component owns bounded numerical geometry of declared SPD covariance matrices. [Stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md).

| Property | Implemented boundary |
| --- | --- |
| API | covariance_geometry.run, validate_request, validate_result |
| CLI | One bounded JSON request via python -m covariance_geometry |
| Numerical operation | Affine-invariant distance and sampled SPD geodesic |
| Inputs | Declared SPD matrices, metric, common ordered coordinates/units/frame and tolerance budgets |
| Outputs | Full request, matrices, eigenvalue margins, conditioning, invariant residuals and canonical artifact digest |
| Workbench connection | An explicit adapter may retain the native object; this provider does not own sessions |
| Authority | No state estimation, calibration, physical accuracy or admission claim |

This role differs from JSPT covariance transport: a path between two declared matrices does not assert an estimator transition, a sensitivity pushforward or a calibrated uncertainty model.

The native digest identifies content. CIW owns invocation identities, retained source bytes, provider revision bindings, history, inspection and replay. Display names do not rename package/schema/operation identities. Adapters must bind exact source revisions and preserve numerical scope; a moving default branch is not a runtime pin.

See [the numerical contract](SCOPE.md), [runnable examples](../README.md) and [contributor invariants](../CONTRIBUTING.md). Private datasets and deployment configuration remain outside this repository; the MIT license does not alter source-data rights or repository visibility.
