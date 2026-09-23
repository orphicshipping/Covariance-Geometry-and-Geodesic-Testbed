# Numerical scope and contract

**Status: bounded executable reference.** Operation `affine-invariant-geodesic-v1` implements `g_A(U,V) = trace(A^-1 U A^-1 V)` on SPD matrices.

## Request

`covariance-geometry-request-v1` requires exactly these fields:

| Field | Contract |
| --- | --- |
| schema | covariance-geometry-request-v1 |
| experiment_id | Nonempty text, at most 128 characters |
| metric | affine_invariant |
| coordinates | 1..8 ordered, distinct {name,unit} declarations |
| frame | Nonempty declaration of the common coordinate frame |
| covariance_a, covariance_b | Matching square, exactly symmetric finite matrices; entries have magnitude at most 1e6 |
| parameters | 2..33 strictly increasing numbers, beginning at 0 and ending at 1 |
| settings | All five explicit budgets below |

Coordinates and units are declarations, without conversion or physical authentication. Entry (i,j) has the product of the declared coordinate units. Metric distance is dimensionless. Both matrices must already use the same ordering and frame. Unknown fields, numeric booleans, missing entries, NaN, infinity and duplicate JSON keys are refused.

| Setting | Allowed range | Meaning |
| --- | --- | --- |
| symmetry_tolerance | 1e-14..1e-8 | Maximum intermediate asymmetry divided by max(1,Frobenius norm) |
| eigenvalue_floor | 1e-12..1e-2 | Every input and sampled covariance eigenvalue must be strictly greater |
| condition_limit | 1..1e6 | Maximum spectral condition number of inputs, samples and whitened relative problems |
| relative_tolerance | 1e-12..1e-6 | Relative term of invariant and decomposition residual budgets |
| absolute_tolerance | 1e-12..1e-6 | Absolute term of those budgets |

Input matrices require exact symmetry even below the roundoff budget. NumPy's eigensolver reads one triangle, so accepting an asymmetric input would silently reinterpret data. Input repair is unsupported. Computed matrices may be averaged with their transposes only after passing the roundoff bound; observed asymmetry, budget and adjustment norm are retained. No negative eigenvalue is clipped. Relative SPD problems require `lambda_min > 8*n*eps*max(abs(lambda))`. A relative problem can fail conditioning even when both endpoints pass independently.

## Result and checks

`covariance-geometry-result-v1` retains request, request_digest, metric, dimension, distance, distance_unit, samples, input_evidence, evidence, runtime, authority and artifact_digest. Its operation is `affine-invariant-geodesic-v1` and claim_scope is `declared-spd-affine-invariant-geometry`.

Each sample retains parameter, covariance, spectrum, distance_from_a and distance_to_b. Spectra retain eigenvalues, minimum_eigenvalue, maximum_eigenvalue, eigenvalue_floor, eigenvalue_margin, condition_number, log_determinant, matrix_frobenius, decomposition_residual and decomposition_budget. The recorded matrix_frobenius is the scale used for `absolute_tolerance + relative_tolerance*matrix_frobenius`, including the otherwise unretained relative matrix. Each roundoff record likewise retains the pre-averaging matrix_frobenius used for `symmetry_tolerance*max(1,matrix_frobenius)`. These scales let offline consumers check the claimed budget calculations without reconstructing numerical intermediates.

Checks enforce distance symmetry, both endpoints, distances t*d(A,B) and (1-t)*d(A,B), and affine interpolation of the log determinant. Their budgets are `absolute_tolerance + relative_tolerance*abs(reference_scale)`. Failed checks refuse the operation. Retained norms and residuals are reported numerical evidence, not independent authentication of an eigendecomposition.

The API preserves supplied JSON values in request, including integer versus float encodings. Digests are `sha256:` plus SHA-256 of UTF-8 JSON with sorted keys, compact separators, ensure_ascii=False and allow_nan=False. Artifact digest excludes only its own field. Results contain no timestamps or invocation IDs. Same-runtime request content is deterministic; different BLAS builds can produce different last bits and digests.

validate_request checks metadata and input admissibility. validate_result recomputes the same operation and requires exact agreement, including invariants and content bindings. It is a same-runtime check, not an independent oracle. Separate analytic and metamorphic tests provide reference validation evidence.

The CLI accepts at most 65,536 exact input bytes; the API also bounds canonical request size. Results are bounded to 524,288 bytes. Requests cannot supply code paths, arbitrary functions, executables or filesystem destinations.

## Exclusions

No filtering, smoothing, SLAM, covariance calibration, Bayesian inference, surface geodesics, stability certification, cryptographic proving, state admission or production acceptance is implemented. Semidefinite/singular matrices, alternative metrics, transport, extrapolation and regularization are unsupported. A declared covariance is not evidence of calibrated physical error.
