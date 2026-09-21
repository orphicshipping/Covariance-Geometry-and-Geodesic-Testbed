# Covariance Geometry and Geodesic Testbed in the instrumentation stack

Notation Systems develops computational instrumentation and evidence infrastructure for industrial and cyber-physical systems.
This component owns **geometry of covariance matrices**. The [stack map](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/STACK.md) locates all public components and distinguishes implemented paths from specifications and scaffolds.

## Current boundary

| Property | Scope |
| --- | --- |
| Implementation | Planned scaffold; metadata checks only |
| Workbench connection | No numerical implementation or adapter |
| Inputs | Proposed subject: symmetric positive-definite covariance matrices and a declared metric. |
| Outputs | Current deliverable: project declaration, scope and scaffold checks. |

This scaffold is distinct from the implemented covariance transport in JSPT and CIW. It does not provide filtering, calibration or an SPD-geodesic library.

## Declared evidence boundary

```mermaid
flowchart TD
I["Proposed matrix input declaration"] -. "required evidence" .-> E["Declared evidence boundary"]
  C["Metric, coordinates and frame"] -. "declared convention" .-> E
  D["Eigenvalue margins and invariant checks"] -. "required evidence" .-> E
  B["Tolerance budget and artifact digest"] -. "required evidence" .-> E
  E -. "not implemented" .-> N["No numerical admission or result"]
  J["JSPT covariance transport"] -. "separate implemented role" .-> C
```

Dotted arrows describe declared evidence obligations and a separate component role; none is an implemented numerical flow or admission gate. A covariance requires ordered quantities, units and frame meaning, while a matrix-geodesic experiment also requires an explicit metric. Metadata tests do not evaluate eigenvalue margins, establish calibration or validate an SPD-geodesic algorithm. JSPT transport remains a separate implemented responsibility.

[Instrumentation diagram atlas](https://github.com/giasonpooni/Computational-Instrumentation-Workbench/blob/main/docs/DIAGRAMS.md).

## Interoperability

Integrations use the component's documented contract and an explicit adapter. They preserve source observations, ordered quantities, units, coordinate/frame meaning, time semantics, missingness and declared uncertainty where applicable. An unimplemented field or conversion must be reported as unsupported rather than silently inferred.

Evidence identity names the source record; operation identity names the versioned computation; execution identity names an invocation; result identity names its output; verification identity names a scoped check. These are integration requirements, not a claim that every standalone repository already implements all five record types.

Display names and repository locations do not rename packages, schemas, operation IDs, retained corpus keys or historical runtime pins. CIW integrations use the exact source revisions named in its runtime manifests and operating guides; a provider's current default branch is not a substitute for that binding. Published numerical records retain their original run scope.

## Technical references

- [Overview and runnable instructions](../README.md)
- [docs/SCOPE.md](SCOPE.md)
- [CONTRIBUTING.md](../CONTRIBUTING.md)

Private customer state, deployment configuration and calibration knowledge are outside this public component description. Applicable repository licenses and source-data rights remain controlling; a shared stack identity is not a license grant or a change of repository visibility.
