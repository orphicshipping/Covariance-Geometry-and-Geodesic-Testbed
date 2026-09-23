import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RepositoryContractTests(unittest.TestCase):
    def test_manifest_declares_a_bounded_reference_operation(self) -> None:
        payload = json.loads((ROOT / "portfolio-project.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["schema"], "portfolio-project-v1")
        self.assertEqual(payload["project"], "Covariance-Geometry-and-Geodesic-Testbed")
        self.assertEqual(payload["status"], "bounded-reference")
        self.assertEqual(payload["operation"], "affine-invariant-geodesic-v1")
        self.assertIn("metric-declaration", payload["required_evidence"])
        self.assertIn("state-estimation", payload["does_not_own"])

    def test_readme_states_executable_scope_and_limits(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        self.assertIn("status: bounded executable reference", readme)
        self.assertIn("not establish calibration", readme)


if __name__ == "__main__":
    unittest.main()
