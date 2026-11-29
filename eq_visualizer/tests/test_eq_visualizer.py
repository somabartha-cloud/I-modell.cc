"""
Comprehensive Unit & API Verification Suite for `eq_visualizer`.

Verifies:
1. Safe parsing without SymPy/Python collisions (`E`, `I`, `S`, `Q`, `lambda`, `xy`).
2. Context-aware pre-integrated meaning guesses (Economics, Geometry, Physics).
3. Exact decimal-to-Q rationalization & certified lex Gröbner elimination.
4. Rational denominator clearing with Zariski-open Q(x) != 0 guards and spurious root filtering.
5. Real V_R(I) vs. Complex V_C(I) multiplicity distinction & Jacobian singularity audit.
6. Transcendental fallback + AST-safe GeoGebra 3D command compilation & Plotly grid sampling.
7. Interactive explanation of symbols, generators, elimination steps, sensitivities, and concepts.
8. Standalone FastAPI routes (`/`, `/api/health`, `/api/presets`, `/api/symbols/guess`, `/api/analyze`, `/api/explain`).
"""

from __future__ import annotations

import unittest
from fastapi.testclient import TestClient

from eq_visualizer.engine import EquationVisualizationEngine
from eq_visualizer.main import app


class TestEquationVisualizationEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = EquationVisualizationEngine()

    def test_symbol_collision_protection_and_econ_guesses(self) -> None:
        eqs = [
            "0.5*r + 0.4*Y + 1.2*E - G = 0",
            "-r + 0.5*Y - 50 = 0",
            "lambda * I - S = 0",
        ]
        res = self.engine.parse_and_guess_symbols(eqs)
        names = [s["name"] for s in res["symbols"]]
        self.assertEqual(names, ["r", "Y", "E", "G", "lambda", "I", "S"])
        self.assertEqual(res["domain_detected"], "economics")
        meanings = {s["name"]: s["meaning"].lower() for s in res["symbols"]}
        self.assertIn("interest", meanings["r"])
        self.assertIn("output", meanings["Y"])
        self.assertIn("energy", meanings["E"])

    def test_islm_lex_elimination_and_exact_sensitivities(self) -> None:
        preset = self.engine.get_presets()["islm_macro"]
        res = self.engine.analyze_system(
            equations=preset["equations"],
            symbols_config=preset["symbols"],
            domain=preset["domain"],
            resolution=18,
        )
        lex = res["lex_description"]
        self.assertTrue(lex["is_polynomial_ideal"])
        self.assertEqual(lex["ordered_variables"], ["r", "Y", "E", "G"])
        # Step 1 of elimination chain must eliminate r and keep only (Y, E, G)
        elim_1 = lex["elimination_chain"][1]
        self.assertEqual(elim_1["eliminated_variables"], ["r"])
        self.assertEqual(len(elim_1["generators"]), 1)
        self.assertNotIn("r", elim_1["generators"][0])

        # Verify closed-form Y*(E, G) sensitivities: dY/dG = 1/0.65 ≈ 1.538462, dY/dE = -1.2/0.65 ≈ -1.846154
        y_sol = next(s for s in lex["explicit_solutions"] if s["target"] == "Y")
        self.assertAlmostEqual(y_sol["sensitivities"]["G"]["numeric"], 1.0 / 0.65, places=5)
        self.assertAlmostEqual(y_sol["sensitivities"]["E"]["numeric"], -1.2 / 0.65, places=5)

        # Verify GeoGebra 3D projected (E, G, Y) onto (x, y, z) cleanly
        ggb = res["visualization"]["geogebra"]
        self.assertTrue(res["visualization"]["used_elimination_projection"])
        self.assertEqual(ggb["axes_mapping"], {"x": "E", "y": "G", "z": "Y"})
        self.assertIn("eq1(x, y) =", ggb["script_text"])

    def test_twisted_cubic_elimination(self) -> None:
        res = self.engine.analyze_system(
            equations=["y - x^2 = 0", "z - x^3 = 0"],
            domain=[-2.0, 2.0],
            resolution=16,
        )
        elim_1 = res["lex_description"]["elimination_chain"][1]
        gen_str = " ".join(elim_1["generators"])
        self.assertTrue("y**3 - z**2" in gen_str or "z**2 - y**3" in gen_str)
        # Should emit parametric 3D space curve for GeoGebra
        self.assertIn("Curve(", res["visualization"]["geogebra"]["script_text"])

    def test_rational_clearing_and_spurious_root_filtering(self) -> None:
        # (x^2 - y^2) / (x - 1) = 0 and y = 1 has roots x = 1 (FORBIDDEN by x-1 != 0) and x = -1 (VALID)!
        res = self.engine.analyze_system(
            equations=["(x^2 - y^2) / (x - 1) = 0", "y - 1 = 0"],
            domain=[-3.0, 3.0],
            resolution=16,
        )
        guards = res["critical_audit"]["domain_guards"]
        self.assertEqual(len(guards), 1)
        self.assertIn("x - 1", guards[0]["expr"])

        real_roots = res["lex_description"]["real_roots"]
        excluded = res["lex_description"]["excluded_by_domain_guards"]
        self.assertEqual(real_roots, [[-1.0, 1.0]])
        self.assertEqual(excluded, [[1.0, 1.0]])

    def test_zero_dim_real_vs_complex_and_implicit_xy(self) -> None:
        # Implicit 2-char 'xy = 1' should auto-split because x and y appear in 'x^2 + y^2 = 4'
        res = self.engine.analyze_system(
            equations=["x^2 + y^2 = 4", "xy = 1"],
            domain=[-3.0, 3.0],
            resolution=18,
        )
        self.assertEqual(res["lex_description"]["quotient_dimension"], 4)
        self.assertEqual(len(res["lex_description"]["real_roots"]), 4)

        # Complex-only roots: x^2 + 1 = 0 -> quotient dim = 2, real roots = 0
        res_complex = self.engine.analyze_system(equations=["x^2 + 1 = 0"], domain=[-3.0, 3.0])
        self.assertEqual(res_complex["lex_description"]["quotient_dimension"], 2)
        self.assertEqual(len(res_complex["lex_description"]["real_roots"]), 0)

    def test_whitney_umbrella_singularity_detection(self) -> None:
        res = self.engine.analyze_system(
            equations=["x^2 - y^2 * z = 0"],
            domain=[-2.0, 2.0],
            resolution=16,
        )
        self.assertIn("singular", res["critical_audit"]["jacobian_summary"].lower())

    def test_transcendental_fallback_ast_safe_geogebra(self) -> None:
        preset = self.engine.get_presets()["wavelet_transcendental"]
        res = self.engine.analyze_system(
            equations=preset["equations"],
            symbols_config=preset["symbols"],
            domain=preset["domain"],
            resolution=16,
        )
        self.assertFalse(res["lex_description"]["is_polynomial_ideal"])
        script = res["visualization"]["geogebra"]["script_text"]
        # Ensure AST replacement kept 'exp(' intact while mapping (x, y, z)
        self.assertIn("exp(", script)
        self.assertIn("cos(2*x)", script)
        self.assertEqual(res["visualization"]["plotly"]["surfaces"][0]["kind"], "explicit_surface")

    def test_interactive_explanations_custom_meaning(self) -> None:
        custom_syms = [
            {"name": "r", "role": "variable", "value": 10.0, "meaning": "Central bank borrowing rate"},
            {"name": "Y", "role": "variable", "value": 100.0, "meaning": "National industrial output"},
            {"name": "E", "role": "variable", "value": 20.0, "meaning": "Natural gas benchmark price"},
            {"name": "G", "role": "variable", "value": 17.0, "meaning": "Fiscal relief package"},
        ]
        eqs = ["0.5*r + 0.4*Y + 1.2*E - G = 0", "-r + 0.5*Y - 50 = 0"]

        exp_sym = self.engine.explain_query("Y", eqs, symbols_config=custom_syms)
        self.assertIn("National industrial output", exp_sym["domain_meaning"])

        exp_deriv = self.engine.explain_query("dY/dE", eqs, symbols_config=custom_syms)
        self.assertIn("National industrial output", exp_deriv["domain_meaning"])
        self.assertIn("Natural gas benchmark price", exp_deriv["domain_meaning"])

        exp_lex = self.engine.explain_query("lex", eqs, symbols_config=custom_syms)
        self.assertIn("Central bank borrowing rate", exp_lex["domain_meaning"])

    def test_all_presets_immediate_geogebra_framing_and_bounded_geometry(self) -> None:
        presets = self.engine.get_presets()
        self.assertGreaterEqual(len(presets), 7)

        for key, p in presets.items():
            with self.subTest(preset=key):
                res = self.engine.analyze_system(
                    equations=p["equations"],
                    symbols_config=p["symbols"],
                    domain=p["domain"],
                    resolution=16,
                )
                ggb = res["visualization"]["geogebra"]
                bounds = ggb["bounds"]
                # Every preset must emit valid finite auto-frame bounds
                for axis in ("x", "y", "z"):
                    lo = bounds[f"{axis}min"]
                    hi = bounds[f"{axis}max"]
                    self.assertLess(lo, hi, f"{key}: {axis} bounds invalid ({lo}, {hi})")
                # Short axis labels (no long parenthetical descriptions that overlap in 3D)
                for axis in ("x", "y", "z"):
                    self.assertLessEqual(len(ggb["axis_labels"][axis]), 12)
                    self.assertNotIn("(", ggb["axis_labels"][axis])

        # Specific checks for IS-LM macro preset
        islm = self.engine.analyze_system(
            equations=presets["islm_macro"]["equations"],
            symbols_config=presets["islm_macro"]["symbols"],
            domain=presets["islm_macro"]["domain"],
            resolution=16,
        )
        ggb_islm = islm["visualization"]["geogebra"]
        self.assertEqual(ggb_islm["axis_labels"], {"x": "E", "y": "G", "z": "Y"})
        self.assertIn("Surface1 = Surface(", ggb_islm["script_text"])
        self.assertLess(ggb_islm["bounds"]["xmin"], 5.0)
        self.assertGreater(ggb_islm["bounds"]["xmax"], 60.0)
        self.assertGreater(ggb_islm["bounds"]["zmax"], 120.0)
        self.assertTrue(
            any(c.get("hide_helper") == "eq1" for c in ggb_islm["commands"]),
            "Bounded Surface1 should hide infinite helper eq1",
        )

        # Whitney umbrella must use pole-free parametric Surface + Handle Curve (no x^2/y^2)
        whitney = self.engine.analyze_system(
            equations=presets["whitney_umbrella"]["equations"],
            symbols_config=presets["whitney_umbrella"]["symbols"],
            domain=presets["whitney_umbrella"]["domain"],
            resolution=16,
        )
        ggb_wh = whitney["visualization"]["geogebra"]
        self.assertIn("Surface(u*v, v, u^2", ggb_wh["script_text"])
        self.assertIn("Curve(0, 0, t", ggb_wh["script_text"])
        self.assertNotIn("/y^2", ggb_wh["script_text"])
        self.assertEqual(whitney["visualization"]["plotly"]["surfaces"][0]["kind"], "isosurface")

        # Sphere & plane must keep Plane eq2 for IntersectPath + bounded Surface2 patch
        sp_res = self.engine.analyze_system(
            equations=presets["sphere_plane_3d"]["equations"],
            symbols_config=presets["sphere_plane_3d"]["symbols"],
            domain=presets["sphere_plane_3d"]["domain"],
            resolution=16,
        )
        ggb_sp = sp_res["visualization"]["geogebra"]
        self.assertIn("Surface2 = Surface(", ggb_sp["script_text"])
        self.assertIn("IntersectPath(eq1, eq2)", ggb_sp["script_text"])
        self.assertIsInstance(ggb_sp["view_direction"], list)
        self.assertEqual(len(ggb_sp["view_direction"]), 3)
        self.assertTrue(all(isinstance(v, (int, float)) for v in ggb_sp["view_direction"]))

        sp_curve = sp_res["visualization"]["plotly"]["space_curve"]
        self.assertTrue(sp_curve["ordered"])
        self.assertGreaterEqual(len(sp_curve["x"]), 100)
        for cx, cy, cz in zip(sp_curve["x"], sp_curve["y"], sp_curve["z"]):
            self.assertAlmostEqual(cx * cx + cy * cy + cz * cz, 4.0, delta=1e-2)
            self.assertAlmostEqual(cx + cy + cz, 1.0, delta=1e-2)

        # 2D system should frame top-down along [0, 0, -1]
        ch_res = self.engine.analyze_system(
            equations=presets["circle_hyperbola_2d"]["equations"],
            symbols_config=presets["circle_hyperbola_2d"]["symbols"],
            domain=presets["circle_hyperbola_2d"]["domain"],
            resolution=16,
        )
        self.assertEqual(ch_res["visualization"]["geogebra"]["view_direction"], [0.0, 0.0, -1.0])

    def test_bounds_edge_cases_constant_surface_1d_and_inconsistent(self) -> None:
        # Degenerate near-flat horizontal 3D surface z ≈ 5 -> zmin < 5 < zmax with non-zero padding
        res_const = self.engine.analyze_system(
            equations=["z - 5 - 0.00001*x - 0.00001*y = 0"],
            symbols_config=[
                {"name": "x", "role": "variable", "value": 0.0, "meaning": "x"},
                {"name": "y", "role": "variable", "value": 0.0, "meaning": "y"},
                {"name": "z", "role": "variable", "value": 5.0, "meaning": "z"},
            ],
            domain=[-2.0, 2.0],
            resolution=14,
        )
        self.assertEqual(res_const["visualization"]["plotly"]["mode"], "3D")
        b_const = res_const["visualization"]["geogebra"]["bounds"]
        self.assertLess(b_const["zmin"], 5.0)
        self.assertGreater(b_const["zmax"], 5.0)
        self.assertGreaterEqual(b_const["zmax"] - b_const["zmin"], 2.0)

        # 1D equation x^2 - 4 = 0 -> valid 1D bounds containing both real roots -2 and 2
        res_1d = self.engine.analyze_system(equations=["x^2 - 4 = 0"], domain=[-3.0, 3.0], resolution=14)
        b_1d = res_1d["visualization"]["geogebra"]["bounds"]
        self.assertLess(b_1d["xmin"], -2.0)
        self.assertGreater(b_1d["xmax"], 2.0)
        self.assertLessEqual(b_1d["ymin"], 0.0)
        self.assertGreaterEqual(b_1d["ymax"], 0.0)

        # Inconsistent system must not crash and must return valid finite bounds
        res_inc = self.engine.analyze_system(equations=["x + y = 1", "x + y = 2"], domain=[-3.0, 3.0], resolution=14)
        self.assertTrue(res_inc["lex_description"]["is_inconsistent"])
        b_inc = res_inc["visualization"]["geogebra"]["bounds"]
        self.assertLess(b_inc["xmin"], b_inc["xmax"])
        self.assertLess(b_inc["ymin"], b_inc["ymax"])


class TestFastAPIRoutes(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_health_and_index(self) -> None:
        r_health = self.client.get("/api/health")
        self.assertEqual(r_health.status_code, 200)
        self.assertEqual(r_health.json()["status"], "ok")

        r_idx = self.client.get("/")
        self.assertEqual(r_idx.status_code, 200)
        self.assertIn("Equation Visual Engine", r_idx.text)

    def test_guess_analyze_explain_endpoints(self) -> None:
        r_presets = self.client.get("/api/presets")
        self.assertEqual(r_presets.status_code, 200)
        self.assertIn("islm_macro", r_presets.json()["presets"])

        r_guess = self.client.post(
            "/api/symbols/guess",
            json={"equations": ["P * V - R * T = 0"]},
        )
        self.assertEqual(r_guess.status_code, 200)
        self.assertEqual(r_guess.json()["domain_detected"], "physics")

        r_an = self.client.post(
            "/api/analyze",
            json={
                "equations": ["x^2 + y^2 + z^2 = R^2", "x + y + z = 1"],
                "symbols": [
                    {"name": "x", "role": "variable", "value": 0.0, "meaning": "X axis"},
                    {"name": "y", "role": "variable", "value": 0.0, "meaning": "Y axis"},
                    {"name": "z", "role": "variable", "value": 0.0, "meaning": "Z axis"},
                    {"name": "R", "role": "parameter", "value": 2.0, "meaning": "Sphere radius"},
                ],
                "domain": [-3.0, 3.0],
                "resolution": 16,
            },
        )
        self.assertEqual(r_an.status_code, 200)
        self.assertEqual(r_an.json()["visualization"]["plotly"]["mode"], "3D")

        r_exp = self.client.post(
            "/api/explain",
            json={
                "query": "R",
                "equations": ["x^2 + y^2 + z^2 = R^2"],
                "symbols": [
                    {"name": "x", "role": "variable", "value": 0.0, "meaning": "X axis"},
                    {"name": "y", "role": "variable", "value": 0.0, "meaning": "Y axis"},
                    {"name": "z", "role": "variable", "value": 0.0, "meaning": "Z axis"},
                    {"name": "R", "role": "parameter", "value": 2.0, "meaning": "Sphere radius"},
                ],
            },
        )
        self.assertEqual(r_exp.status_code, 200)
        self.assertIn("Sphere radius", r_exp.json()["domain_meaning"])

    def test_see_through_accordion_and_geogebra_controls_in_index(self) -> None:
        r_idx = self.client.get("/")
        self.assertEqual(r_idx.status_code, 200)
        html = r_idx.text
        # Heavy admin chrome stripped
        self.assertNotIn("bg-wp-sidebar", html)
        self.assertNotIn("bg-wp-bar", html)
        # Compact Audit Pill + tucked drawer + Single-column accordion cards
        for marker in [
            "btn-audit-pill",
            "drawer-audit",
            "panel-summary-strip",
            "panel-step1",
            "panel-step2-lex",
            "panel-step3-viz",
            "panel-step4-explain",
            "btn-ggb-algebra",
            "reframeGeoGebra",
            "setCoordSystem",
            "preventFocus: true",
            "showKeyboardOnFocus: false",
            "applyDefaultPresetAccordionState",
        ]:
            self.assertIn(marker, html, f"Expected UI marker '{marker}' in index.html")


if __name__ == "__main__":
    unittest.main()
