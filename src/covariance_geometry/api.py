"""Affine-invariant distance and sampled geodesics on the SPD cone.

Input matrices must already be exactly symmetric. Only roundoff asymmetry in
computed intermediate matrices is averaged, explicitly bounded and recorded.
No input symmetrization, eigenvalue clipping, jitter, or regularization occurs.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
import math

import numpy as np

REQUEST_SCHEMA = "covariance-geometry-request-v1"
RESULT_SCHEMA = "covariance-geometry-result-v1"
CLAIM_SCOPE = "declared-spd-affine-invariant-geometry"
INPUT_LIMIT = 65536
RESULT_LIMIT = 524288
AUTHORITY = {"state_estimation": "not_performed", "calibration": "not_established",
             "physical_accuracy": "not_established", "admission": "not_performed"}
SETTING_BOUNDS = {"symmetry_tolerance": (1e-14, 1e-8), "eigenvalue_floor": (1e-12, 1e-2),
                  "condition_limit": (1.0, 1e6), "relative_tolerance": (1e-12, 1e-6),
                  "absolute_tolerance": (1e-12, 1e-6)}


def canonical(value):
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise ValueError("Require finite bounded JSON values") from exc


def digest(value):
    return "sha256:" + sha256(canonical(value)).hexdigest()


def _keys(value, names):
    if type(value) is not dict or set(value) != set(names):
        raise ValueError("Unexpected or missing contract fields")


def _number(value, name):
    if type(value) not in (int, float):
        raise ValueError(name + " must be a finite JSON number, not a Boolean")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(name + " is outside binary64 range") from exc
    if not math.isfinite(number) or (type(value) is int and value != number):
        raise ValueError(name + " is not exactly representable as finite binary64")
    return number


def _text(value, name):
    if type(value) is not str or not value.strip() or len(value) > 128 or any(ord(c) < 32 for c in value):
        raise ValueError(name + " must be bounded nonempty text without control characters")


def _matrix(value, dimension, name):
    if type(value) is not list or len(value) != dimension:
        raise ValueError(name + " has the wrong row count")
    rows = []
    for row in value:
        if type(row) is not list or len(row) != dimension:
            raise ValueError(name + " must be square")
        rows.append([_number(item, name) for item in row])
    result = np.array(rows, dtype=np.float64)
    if np.max(np.abs(result)) > 1e6:
        raise ValueError(name + " entries must have magnitude at most 1e6")
    if not np.array_equal(result, result.T):
        raise ValueError(name + " must be exactly symmetric; input projection is not supported")
    return result


def _spectrum(matrix, settings, label, *, covariance=True):
    try:
        eigenvalues, vectors = np.linalg.eigh(matrix)
    except np.linalg.LinAlgError as exc:
        raise ValueError(label + " eigendecomposition did not converge") from exc
    if not np.all(np.isfinite(eigenvalues)) or not np.all(np.isfinite(vectors)):
        raise ValueError(label + " eigendecomposition returned nonfinite values")
    floor = settings["eigenvalue_floor"] if covariance else float(
        8 * len(matrix) * np.finfo(np.float64).eps * max(abs(eigenvalues[0]), abs(eigenvalues[-1])))
    if eigenvalues[0] <= floor:
        raise ValueError(label + " violates the strict positive eigenvalue margin")
    condition = float(eigenvalues[-1] / eigenvalues[0])
    if condition > settings["condition_limit"]:
        raise ValueError(label + " exceeds the declared condition limit")
    residual = float(np.linalg.norm(matrix @ vectors - vectors * eigenvalues, ord="fro"))
    matrix_frobenius = float(np.linalg.norm(matrix, ord="fro"))
    budget = settings["absolute_tolerance"] + settings["relative_tolerance"] * matrix_frobenius
    if residual > budget:
        raise ValueError(label + " eigendecomposition exceeds the declared residual budget")
    evidence = {"eigenvalues": eigenvalues.tolist(), "minimum_eigenvalue": float(eigenvalues[0]),
        "maximum_eigenvalue": float(eigenvalues[-1]), "eigenvalue_floor": float(floor),
        "eigenvalue_margin": float(eigenvalues[0] - floor), "condition_number": condition,
        "log_determinant": float(np.sum(np.log(eigenvalues))),
        "matrix_frobenius": matrix_frobenius,
        "decomposition_residual": residual, "decomposition_budget": float(budget)}
    return eigenvalues, vectors, evidence


def validate_request(request):
    """Validate bounded metadata, exact symmetry, SPD margins and conditioning.

    Returns a detached copy preserving the supplied JSON values. This function
    executes numerical input checks, but does not run a geodesic or modify input.
    """
    if len(canonical(request)) > INPUT_LIMIT:
        raise ValueError("Request exceeds 65536 bytes")
    _keys(request, {"schema", "experiment_id", "metric", "coordinates", "frame", "covariance_a", "covariance_b", "parameters", "settings"})
    if request["schema"] != REQUEST_SCHEMA or request["metric"] != "affine_invariant":
        raise ValueError("Only the declared affine-invariant SPD metric is supported")
    _text(request["experiment_id"], "experiment_id")
    _text(request["frame"], "frame")
    coordinates = request["coordinates"]
    if type(coordinates) is not list or not 1 <= len(coordinates) <= 8:
        raise ValueError("Declare 1..8 ordered coordinates")
    names = []
    for coordinate in coordinates:
        _keys(coordinate, {"name", "unit"})
        _text(coordinate["name"], "coordinate name")
        _text(coordinate["unit"], "coordinate unit")
        names.append(coordinate["name"])
    if len(set(names)) != len(names):
        raise ValueError("Coordinate names must be distinct")
    _keys(request["settings"], SETTING_BOUNDS)
    settings = {}
    for name, (lower, upper) in SETTING_BOUNDS.items():
        value = _number(request["settings"][name], name)
        if not lower <= value <= upper:
            raise ValueError(name + " exceeds the bounded profile")
        settings[name] = value
    parameters = request["parameters"]
    if type(parameters) is not list or not 2 <= len(parameters) <= 33:
        raise ValueError("Declare 2..33 geodesic parameters including both endpoints")
    values = [_number(t, "parameter") for t in parameters]
    if values[0] != 0 or values[-1] != 1 or any(a >= b for a, b in zip(values, values[1:])):
        raise ValueError("Parameters must strictly increase from zero to one")
    for name in ("covariance_a", "covariance_b"):
        matrix = _matrix(request[name], len(coordinates), name)
        _spectrum(matrix, settings, name)
    return deepcopy(request)


def _symmetric(matrix, settings, stage, records):
    if not np.all(np.isfinite(matrix)):
        raise ValueError(stage + " produced nonfinite matrix entries")
    asymmetry = float(np.max(np.abs(matrix - matrix.T)))
    matrix_frobenius = float(np.linalg.norm(matrix, ord="fro"))
    budget = settings["symmetry_tolerance"] * max(1.0, matrix_frobenius)
    if asymmetry > budget:
        raise ValueError(stage + " has asymmetry beyond the declared roundoff budget")
    symmetric = (matrix + matrix.T) * 0.5
    records.append({"stage": stage, "matrix_frobenius": matrix_frobenius,
        "max_asymmetry": asymmetry, "allowed_asymmetry": float(budget),
        "averaging_adjustment_frobenius": float(np.linalg.norm(matrix - symmetric, ord="fro"))})
    return symmetric


def _power(eigenvalues, vectors, power):
    return (vectors * np.power(eigenvalues, power)) @ vectors.T


def _distance(a, b, settings, stage, records):
    eigenvalues, vectors, _ = _spectrum(a, settings, stage + ":base")
    inverse = _power(eigenvalues, vectors, -0.5)
    relative = _symmetric(inverse @ b @ inverse, settings, stage, records)
    relative_eigenvalues, _, _ = _spectrum(relative, settings, stage + ":relative", covariance=False)
    return float(np.linalg.norm(np.log(relative_eigenvalues)))


def _check(name, residual, scale, settings):
    budget = float(settings["absolute_tolerance"] + settings["relative_tolerance"] * abs(scale))
    if not math.isfinite(residual) or residual > budget:
        raise ValueError(name + " failed its declared numerical invariant budget")
    return {"name": name, "residual": float(residual), "budget": budget, "passed": True}


def run(request):
    """Compute the requested geometry and refuse if numerical invariants fail."""
    request = validate_request(request)
    settings, dimension = request["settings"], len(request["coordinates"])
    a = np.array(request["covariance_a"], dtype=np.float64)
    b = np.array(request["covariance_b"], dtype=np.float64)
    ea, ua, a_evidence = _spectrum(a, settings, "covariance_a")
    _, _, b_evidence = _spectrum(b, settings, "covariance_b")
    records = []
    root, inverse = _power(ea, ua, 0.5), _power(ea, ua, -0.5)
    relative = _symmetric(inverse @ b @ inverse, settings, "relative_covariance", records)
    er, ur, relative_evidence = _spectrum(relative, settings, "relative_covariance", covariance=False)
    distance = float(np.linalg.norm(np.log(er)))
    reverse = _distance(b, a, settings, "reverse_distance", records)
    checks = [_check("distance_symmetry", abs(distance - reverse), distance, settings)]
    samples = []
    for index, parameter in enumerate(request["parameters"]):
        point = _symmetric(root @ _power(er, ur, parameter) @ root, settings, "sample:" + str(index), records)
        _, _, spectrum = _spectrum(point, settings, "sample:" + str(index))
        from_a = _distance(a, point, settings, "distance_from_a:" + str(index), records)
        to_b = _distance(point, b, settings, "distance_to_b:" + str(index), records)
        expected_logdet = (1 - parameter) * a_evidence["log_determinant"] + parameter * b_evidence["log_determinant"]
        checks.extend([
            _check("constant_speed_from_a:" + str(index), abs(from_a - parameter * distance), distance, settings),
            _check("constant_speed_to_b:" + str(index), abs(to_b - (1 - parameter) * distance), distance, settings),
            _check("log_determinant_affinity:" + str(index), abs(spectrum["log_determinant"] - expected_logdet), expected_logdet, settings),
        ])
        if index in (0, len(request["parameters"]) - 1):
            endpoint = a if index == 0 else b
            checks.append(_check("endpoint:" + str(index), float(np.linalg.norm(point - endpoint, ord="fro")),
                                 float(np.linalg.norm(endpoint, ord="fro")), settings))
        samples.append({"parameter": parameter, "covariance": point.tolist(), "spectrum": spectrum,
                        "distance_from_a": from_a, "distance_to_b": to_b})
    result = {"schema": RESULT_SCHEMA, "claim_scope": CLAIM_SCOPE, "operation": "affine-invariant-geodesic-v1",
        "request": request, "request_digest": digest(request), "metric": "affine_invariant", "dimension": dimension,
        "distance": distance, "distance_unit": "1", "samples": samples,
        "input_evidence": {"covariance_a": a_evidence, "covariance_b": b_evidence, "relative_covariance": relative_evidence},
        "evidence": {"invariants": checks, "roundoff_symmetry": records, "input_projection": "not_performed",
                     "regularization": "not_performed", "intermediate_symmetry": "recorded_transpose_averaging"},
        "runtime": {"numpy_version": np.__version__, "arithmetic": "float64", "eigensolver": "numpy.linalg.eigh"},
        "authority": deepcopy(AUTHORITY)}
    result["artifact_digest"] = digest(result)
    if len(canonical(result)) > RESULT_LIMIT:
        raise ValueError("Result exceeds the bounded artifact budget")
    return result


def validate_result(result):
    """Recompute the same-runtime operation and exact retained content bindings.

    This is deterministic recomputation, not an independent solver, proof of
    physical correctness, or a promise of identical bits across BLAS builds.
    """
    if type(result) is not dict or len(canonical(result)) > RESULT_LIMIT:
        raise ValueError("Invalid or oversized covariance geometry result")
    if result.get("artifact_digest") != digest({k:v for k,v in result.items() if k != "artifact_digest"}):
        raise ValueError("Artifact content digest mismatch")
    expected = run(result.get("request"))
    if canonical(result) != canonical(expected):
        raise ValueError("Result differs from its retained request, numerical invariants or authority scope")
    return deepcopy(result)
