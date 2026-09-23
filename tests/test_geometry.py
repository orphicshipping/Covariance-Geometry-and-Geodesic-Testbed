"""Analytical, metamorphic and refusal tests for the numerical operation."""
from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

import numpy as np

from covariance_geometry import run, validate_request, validate_result
from covariance_geometry.api import canonical, digest

ROOT = Path(__file__).resolve().parents[1]


def request():
    return json.loads((ROOT / "examples/request.json").read_text(encoding="utf-8"))


def exact_symmetric(matrix):
    """Explicitly construct a symmetric test fixture; never repair user input."""
    matrix = np.asarray(matrix)
    return ((matrix + matrix.T) * 0.5).tolist()


def noncommuting():
    value = request()
    value["covariance_a"] = [[3, 1], [1, 2]]
    value["covariance_b"] = [[2, -0.5], [-0.5, 4]]
    return value


class NumericalTests(unittest.TestCase):
    def test_diagonal_analytic_distance_and_entire_geodesic(self):
        value = request()
        value["covariance_b"] = [[9, 0], [0, 1]]
        result = run(value)
        self.assertAlmostEqual(result["distance"], math.hypot(math.log(9), math.log(0.25)), places=13)
        for sample in result["samples"]:
            t = sample["parameter"]
            expected = np.diag([9**t, 4**(1-t)])
            np.testing.assert_allclose(sample["covariance"], expected, rtol=1e-13, atol=1e-13)

    def test_commuting_rotated_matrices_match_scalar_powers(self):
        q = np.array([[0.6, -0.8], [0.8, 0.6]])
        value = request()
        value["covariance_a"] = exact_symmetric(q @ np.diag([1, 4]) @ q.T)
        value["covariance_b"] = exact_symmetric(q @ np.diag([9, 1]) @ q.T)
        result = run(value)
        self.assertAlmostEqual(result["distance"], math.hypot(math.log(9), math.log(0.25)), places=12)
        for sample in result["samples"]:
            t = sample["parameter"]
            np.testing.assert_allclose(sample["covariance"], q @ np.diag([9**t, 4**(1-t)]) @ q.T,
                                       rtol=1e-12, atol=1e-12)

    def test_one_dimensional_log_ratio(self):
        value = request()
        value.update(coordinates=[{"name": "scalar", "unit": "m"}], covariance_a=[[2]], covariance_b=[[18]])
        result = run(value)
        self.assertAlmostEqual(result["distance"], math.log(9), places=13)
        self.assertAlmostEqual(result["samples"][2]["covariance"][0][0], 6, places=13)

    def test_nonorthogonal_congruence_invariance(self):
        original = noncommuting()
        transform = np.array([[1.2, 0.4], [-0.3, 0.9]])
        changed = deepcopy(original)
        for name in ("covariance_a", "covariance_b"):
            changed[name] = exact_symmetric(transform @ np.array(original[name]) @ transform.T)
        base, moved = run(original), run(changed)
        self.assertAlmostEqual(base["distance"], moved["distance"], places=12)
        for left, right in zip(base["samples"], moved["samples"]):
            np.testing.assert_allclose(right["covariance"], transform @ np.array(left["covariance"]) @ transform.T,
                                       rtol=1e-11, atol=1e-11)

    def test_midpoint_riccati_characterization(self):
        value = noncommuting()
        midpoint = np.array(run(value)["samples"][2]["covariance"])
        # Independent characterization X A^-1 X = B of the SPD geometric mean.
        np.testing.assert_allclose(midpoint @ np.linalg.solve(np.array(value["covariance_a"]), midpoint),
                                   value["covariance_b"], rtol=1e-12, atol=1e-12)

    def test_reverse_geodesic_and_distance_symmetry(self):
        value = noncommuting()
        reverse = deepcopy(value)
        reverse["covariance_a"], reverse["covariance_b"] = value["covariance_b"], value["covariance_a"]
        first, second = run(value), run(reverse)
        self.assertAlmostEqual(first["distance"], second["distance"], places=12)
        for left, right in zip(first["samples"], reversed(second["samples"])):
            np.testing.assert_allclose(left["covariance"], right["covariance"], rtol=1e-12, atol=1e-12)

    def test_endpoint_and_constant_speed_checks_bind_actual_samples(self):
        value = noncommuting()
        result = run(value)
        np.testing.assert_allclose(result["samples"][0]["covariance"], value["covariance_a"], atol=1e-12)
        np.testing.assert_allclose(result["samples"][-1]["covariance"], value["covariance_b"], atol=1e-12)
        for sample in result["samples"]:
            self.assertAlmostEqual(sample["distance_from_a"], sample["parameter"] * result["distance"], places=12)
            self.assertAlmostEqual(sample["distance_to_b"], (1-sample["parameter"]) * result["distance"], places=12)
            self.assertGreater(sample["spectrum"]["eigenvalue_margin"], 0)
        for check in result["evidence"]["invariants"]:
            self.assertLessEqual(check["residual"], check["budget"])
            self.assertIs(check["passed"], True)

    def test_identical_inputs_and_repeated_eigenvalues(self):
        value = request()
        value["covariance_a"] = value["covariance_b"] = [[3, 0], [0, 3]]
        result = run(value)
        self.assertLess(result["distance"], 1e-14)
        for sample in result["samples"]:
            np.testing.assert_allclose(sample["covariance"], value["covariance_a"], atol=1e-13)

    def test_eight_dimensions_and_sample_budget_boundary(self):
        value = request()
        value.update(coordinates=[{"name": str(i), "unit": "1"} for i in range(8)],
            covariance_a=np.eye(8).tolist(), covariance_b=(2*np.eye(8)).tolist(),
            parameters=[i/32 for i in range(33)])
        result = run(value)
        self.assertEqual(len(result["samples"]), 33)
        self.assertAlmostEqual(result["distance"], math.sqrt(8)*math.log(2), places=12)

    def test_raw_request_numeric_types_and_content_digest_are_preserved(self):
        value = request()
        original = deepcopy(value)
        result = run(value)
        self.assertEqual(canonical(result["request"]), canonical(original))
        self.assertEqual(value, original)
        self.assertEqual(result["request_digest"], digest(original))
        self.assertEqual(result["artifact_digest"], digest({k:v for k,v in result.items() if k != "artifact_digest"}))
        self.assertEqual(validate_result(result), result)
        self.assertEqual(run(value), result)
        value["covariance_a"][0][0] = 1.0
        self.assertNotEqual(run(value)["request_digest"], result["request_digest"])

    def test_roundoff_handling_is_bounded_and_explicit(self):
        result = run(noncommuting())
        self.assertEqual(result["evidence"]["input_projection"], "not_performed")
        self.assertEqual(result["evidence"]["regularization"], "not_performed")
        for record in result["evidence"]["roundoff_symmetry"]:
            self.assertLessEqual(record["max_asymmetry"], record["allowed_asymmetry"])
            self.assertGreaterEqual(record["averaging_adjustment_frobenius"], 0)

    def test_recorded_scales_bind_every_decomposition_and_roundoff_budget(self):
        value = noncommuting()
        result = run(value)
        settings = value["settings"]
        spectra = list(result["input_evidence"].values()) + [sample["spectrum"] for sample in result["samples"]]
        for spectrum in spectra:
            self.assertGreater(spectrum["matrix_frobenius"], 0)
            self.assertEqual(spectrum["decomposition_budget"], settings["absolute_tolerance"] +
                             settings["relative_tolerance"] * spectrum["matrix_frobenius"])
        for name in ("covariance_a", "covariance_b"):
            self.assertEqual(result["input_evidence"][name]["matrix_frobenius"],
                             float(np.linalg.norm(value[name], ord="fro")))
        for sample in result["samples"]:
            self.assertEqual(sample["spectrum"]["matrix_frobenius"],
                             float(np.linalg.norm(sample["covariance"], ord="fro")))
        for record in result["evidence"]["roundoff_symmetry"]:
            self.assertEqual(record["allowed_asymmetry"], settings["symmetry_tolerance"] *
                             max(1.0, record["matrix_frobenius"]))


class RefusalTests(unittest.TestCase):
    def test_matrix_refusal_battery(self):
        invalid = [None, [], [[1, 0]], [[1, 0], [0, 0]], [[1, 2], [2, 1]],
            [[1, 1e-16], [0, 1]], [[True, 0], [0, 1]], [[float("nan"), 0], [0, 1]],
            [[float("inf"), 0], [0, 1]], [[1e-8, 0], [0, 1]], [[1e-5, 0], [0, 100]],
            [[1000001, 0], [0, 1]], [[10**500, 0], [0, 1]], [["1", 0], [0, 1]]]
        for matrix in invalid:
            with self.subTest(matrix=repr(matrix)[:80]):
                value = request()
                value["covariance_a"] = matrix
                with self.assertRaises(ValueError):
                    run(value)

    def test_unknown_fields_and_undeclared_conventions(self):
        mutations = [("schema", "unknown"), ("metric", "log_euclidean"), ("frame", ""),
            ("coordinates", [{"name": "x", "unit": "1"}, {"name": "x", "unit": "1"}]),
            ("coordinates", [{"name": "x", "unit": ""}]), ("execute", "arbitrary.py")]
        for key, value in mutations:
            with self.subTest(key=key):
                obj = request()
                obj[key] = value
                with self.assertRaises(ValueError):
                    run(obj)

    def test_sampling_refusal_battery(self):
        for parameters in ([0], [0, 0, 1], [1, 0], [-1, 0, 1], [0, 2, 1], [0, True],
                           [0.1, 1], [0, 0.9], [i/33 for i in range(34)], None):
            with self.subTest(parameters=parameters):
                value = request()
                value["parameters"] = parameters
                with self.assertRaises(ValueError):
                    run(value)

    def test_invalid_tolerance_and_condition_budgets(self):
        for key, number in (("symmetry_tolerance", 0), ("eigenvalue_floor", -1), ("condition_limit", 1e12),
                            ("relative_tolerance", True), ("absolute_tolerance", float("inf"))):
            with self.subTest(setting=key):
                value = request()
                value["settings"][key] = number
                with self.assertRaises(ValueError):
                    run(value)

    def test_relative_problem_condition_is_bounded_too(self):
        value = request()
        value["covariance_a"] = [[1, 0], [0, 10000]]
        value["covariance_b"] = [[10000, 0], [0, 1]]
        validate_request(value)
        with self.assertRaisesRegex(ValueError, "relative_covariance.*condition"):
            run(value)

    def test_resealed_numeric_and_authority_tampering(self):
        for target in ("distance", "sample", "authority", "invariant", "request", "unexpected"):
            with self.subTest(target=target):
                result = run(request())
                if target == "distance":
                    result["distance"] += 0.25
                elif target == "sample":
                    result["samples"][1]["covariance"][0][0] += 1
                elif target == "authority":
                    result["authority"]["calibration"] = "established"
                elif target == "invariant":
                    result["evidence"]["invariants"][0]["residual"] = 100
                elif target == "request":
                    result["request"]["frame"] = "another-frame"
                else:
                    result["unexpected"] = True
                result["artifact_digest"] = digest({k:v for k,v in result.items() if k != "artifact_digest"})
                with self.assertRaises(ValueError):
                    validate_result(result)


class CliTests(unittest.TestCase):
    def invoke(self, raw):
        return subprocess.run([sys.executable, "-m", "covariance_geometry"], input=raw,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)

    def test_real_json_cli_matches_public_api(self):
        value = request()
        process = self.invoke(canonical(value))
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout), run(value))
        self.assertEqual(process.stderr, b"")

    def test_cli_refuses_malformed_ambiguous_and_oversized_input(self):
        for raw in (b"", b"null", b"[]", b'{"schema":1,"schema":2}', b'{"x":NaN}', b" "*65537,
                    b'{"x":1e-9999}', b'{}{}', b'\xff'):
            with self.subTest(raw=repr(raw)[:30]):
                process = self.invoke(raw)
                self.assertEqual(process.returncode, 2)
                self.assertEqual(process.stdout, b"")
                self.assertEqual(json.loads(process.stderr)["schema"], "covariance-geometry-refusal-v1")


if __name__ == "__main__":
    unittest.main()
