"""
Unit Test Suite for Hilbert-Gröbner Lab.
Tests:
1. AlgebraEngine: Buchberger algorithm, elimination, quotient ring Macaulay basis, 3D variety sampling,
   Auto-graph system (1D, 2D, 3D, 4D), and Cylindrical Algebraic Decomposition (CAD).
2. HilbertEngine: L² inner product, Gram-Schmidt orthogonalization, function approximation,
   Schrödinger differential operator, Heisenberg uncertainty, Algebraic-Hilbert bridge.
3. FastAPI Endpoints (including /auto-graph and presets).
"""

import unittest
import numpy as np
from fastapi.testclient import TestClient

from math_lab.algebra_engine import AlgebraEngine
from math_lab.hilbert_engine import HilbertEngine
from math_lab.main import app


class TestAlgebraEngine(unittest.TestCase):
    def setUp(self):
        self.engine = AlgebraEngine()

    def test_buchberger_circle_hyperbola(self):
        polys = ["x**2 + y**2 - 1", "x*y - 1/2"]
        vars_ = ["x", "y"]
        res = self.engine.run_buchberger_detailed(polys, vars_, order="lex")
        self.assertTrue(res["converged"])
        self.assertGreater(len(res["steps"]), 0)
        self.assertIn("x + 2*y**3 - 2*y", res["reduced_basis"])
        self.assertIn("y**4 - y**2 + 1/4", res["reduced_basis"])

    def test_elimination_twisted_cubic(self):
        polys = ["y - x**2", "z - x**3"]
        vars_ = ["x", "y", "z"]
        res = self.engine.compute_elimination(polys, vars_, eliminate_vars=["x"])
        self.assertEqual(res["eliminated_variables"], ["x"])
        elim_str = " ".join(res["elimination_generators"])
        self.assertTrue("y**3 - z**2" in elim_str or "z**2 - y**3" in elim_str)

    def test_quotient_ring_macaulay_basis(self):
        polys = ["x**2 + y**2 - 4", "x*y - 1"]
        vars_ = ["x", "y"]
        res = self.engine.compute_quotient_ring_structure(polys, vars_, order="lex")
        self.assertTrue(res["is_zero_dimensional"])
        self.assertEqual(res["quotient_vector_space_dim"], 4)
        std_monos = [m["str"] for m in res["standard_monomials"]]
        self.assertEqual(std_monos, ["1", "y", "y**2", "y**3"])

    def test_sample_variety_3d(self):
        res = self.engine.sample_variety_3d("x**2 + y**2 + z**2 - 1", ["x", "y", "z"], domain=[-1.5, 1.5], resolution=16)
        self.assertEqual(len(res["grid_1d"]), 16)
        self.assertIn("scatter_surface", res)
        self.assertGreater(len(res["scatter_surface"]["x"]), 0)

    def test_auto_graph_1d(self):
        res = self.engine.auto_graph_system(["x"], ["x**3 - 3*x + 1"], domain=[-3.0, 3.0])
        self.assertEqual(res["mode"], "1D_ROOTS")
        self.assertEqual(len(res["intersection_points"]), 3)

    def test_auto_graph_2d_intersection(self):
        res = self.engine.auto_graph_system(["x", "y"], ["x**2 + y**2 - 4", "x*y - 1"], domain=[-3.0, 3.0])
        self.assertEqual(res["mode"], "2D_INTERSECTION")
        self.assertEqual(len(res["intersection_points"]), 4)

    def test_auto_graph_3d_space_curve(self):
        res = self.engine.auto_graph_system(["x", "y", "z"], ["x**2 + y**2 + z**2 - 4", "x + y + z - 1"])
        self.assertEqual(res["mode"], "3D_SPACE_CURVE")
        self.assertIsNotNone(res["space_curve"])
        self.assertGreater(len(res["space_curve"]["x"]), 0)

    def test_auto_graph_4d_with_cad(self):
        res = self.engine.auto_graph_system(
            ["x", "y", "z", "w"],
            ["x**2 + y**2 + z**2 + w**2 - 4"],
            slice_values={"w": 0.5},
            use_cad_fallback=True,
        )
        self.assertEqual(res["mode"], "ND_HYPER_MANIFOLD")
        self.assertTrue(res["cad_enabled"])
        self.assertIsNotNone(res["cad_decomposition"])
        self.assertGreater(len(res["cad_decomposition"]["cylindrical_cells"]), 0)


class TestHilbertEngine(unittest.TestCase):
    def setUp(self):
        self.engine = HilbertEngine(default_points=300)

    def test_inner_product_and_norm(self):
        x = np.linspace(-1.0, 1.0, 300)
        dx = float(x[1] - x[0])
        val = self.engine.inner_product(np.ones_like(x), np.ones_like(x), dx)
        self.assertAlmostEqual(val, 2.0, places=2)

    def test_gram_schmidt_monomials(self):
        res = self.engine.run_gram_schmidt(basis_type="monomials", num_functions=4, interval=[-1.0, 1.0])
        self.assertEqual(len(res["steps"]), 4)
        gram = np.array(res["gram_matrix"])
        np.testing.assert_allclose(gram, np.eye(4), atol=1e-2)

    def test_function_approximation_legendre(self):
        res = self.engine.approximate_function(target_expr="abs(x)", basis_family="legendre", max_order=6, interval=[-1.0, 1.0])
        self.assertGreater(res["energy_ratio_pct"], 99.0)

    def test_schrodinger_harmonic_oscillator(self):
        res = self.engine.solve_differential_operator(potential_type="harmonic", v0=20.0, num_eigenvalues=4, domain=[-4.0, 4.0])
        eigenvals = res["eigenvalues"]
        diffs = np.diff(eigenvals)
        self.assertAlmostEqual(diffs[0], diffs[1], delta=0.1)

    def test_quantum_uncertainty_heisenberg(self):
        res = self.engine.compute_quantum_uncertainty(x0=0.0, p0=2.0, sigma=0.8, time_t=0.0)
        self.assertAlmostEqual(res["uncertainty_product"], 0.5, places=3)
        self.assertTrue(res["is_minimum_packet"])

    def test_quotient_hilbert_bridge_stickelberger(self):
        res = self.engine.compute_quotient_hilbert_bridge()
        self.assertLess(res["eigenvalue_error"], 1e-4)


class TestAPIEndpoints(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["status"], "ok")

    def test_presets(self):
        resp = self.client.get("/api/math-lab/presets")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("clebsch_cubic", resp.json()["presets"])

    def test_api_buchberger(self):
        payload = {
            "polynomials": ["x**2 + y**2 - 1", "x*y - 1/2"],
            "variables": ["x", "y"],
            "order": "lex"
        }
        resp = self.client.post("/api/math-lab/grobner/buchberger-steps", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["converged"])

    def test_api_auto_graph_4d(self):
        payload = {
            "variables": ["x", "y", "z", "w"],
            "equations": ["x**2 + y**2 + z**2 + w**2 - 4"],
            "slice_values": {"w": 0.5},
            "use_cad_fallback": True
        }
        resp = self.client.post("/api/math-lab/auto-graph", json=payload)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["mode"], "ND_HYPER_MANIFOLD")
        self.assertTrue(resp.json()["cad_enabled"])


if __name__ == "__main__":
    unittest.main()
