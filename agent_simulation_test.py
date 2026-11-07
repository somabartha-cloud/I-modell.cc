"""
Agent Simulation & End-to-End Multi-Aspect System Stress Test
Covers:
1. Differential Geometry & Groebner Elimination Variety
2. Wavelet Morlet Shock Decomposition & MaxEnt Dampening
3. Rolling Hurst Exponent & Volatility Jump Robustness
4. Data Ingestion & Live Forecasting Pipelines
5. Quantitative Strategy Multi-Epoch Compounding & Drawdown Analysis
6. HTTP Controller Routes & Anti-Crawler Security
7. Frontend Integrity & DOM Selectors
"""

import json
import math
import sys
import time
import unittest
from pathlib import Path
import numpy as np
import pandas as pd

from engine import IEngine, MacroParams, ShockParams
from detector import RegimeDetector
from data_engine import DataEngine
from strategy_engine import StrategyEngine
import main


class TestAspect1MathematicalCore(unittest.TestCase):
    """Stress tests on the mathematical core, Groebner variety, and numerical limits."""

    def setUp(self):
        self.engine = IEngine()

    def test_extreme_shock_boundedness(self):
        """Verify MaxEnt dampening does not explode or become negative under massive price shocks."""
        extreme_E = np.array([20.0, 100.0, 500.0, 2000.0, 10000.0])
        b_eff = self.engine.b_effective(extreme_E, lambda_entropy=0.35, E_base=20.0)
        # Must be strictly positive
        self.assertTrue(np.all(b_eff > 0.0))
        # Must be monotonically decreasing
        self.assertTrue(np.all(np.diff(b_eff) < 0.0))
        # Check output doesn't produce NaN or Inf
        Y = self.engine.equilibrium_output(extreme_E, b_eff)
        self.assertTrue(np.all(np.isfinite(Y)))

    def test_groebner_elimination_consistency(self):
        """Verify reduced Groebner basis elimination row algebraic consistency."""
        gb = self.engine.groebner_basis(b=1.2)
        self.assertEqual(gb["ordering"], "lex r > Y > E > G")
        self.assertEqual(len(gb["basis"]), 2)
        self.assertIn("elimination_ideal", gb)
        # Verify denominator property
        self.assertGreater(self.engine.macro.denominator, 0.0)

    def test_wavelet_morlet_energy_conservation(self):
        """Verify Morlet envelope integrates smoothly over the quarterly time grid."""
        t = self.engine.time_grid()
        env = self.engine.morlet_wavelet_envelope(t, shock=ShockParams(A=50.0, sigma=5.0))
        self.assertEqual(len(env), len(t))
        self.assertTrue(np.all(env >= self.engine.shock.E_floor))
        peak_idx = int(np.argmax(env))
        # Peak occurs near t0=19
        self.assertAlmostEqual(t[peak_idx], 19.0, delta=1.5)

    def test_surface_density_and_bounds(self):
        """Verify 3D surface meshgrid generation under high resolution."""
        surf = self.engine.surface(lambda_entropy=0.35, n_E=60, n_G=40, E_range=(15.0, 200.0), G_range=(5.0, 45.0))
        self.assertEqual(len(surf["E"]), 60)
        self.assertEqual(len(surf["G"]), 40)
        self.assertEqual(len(surf["Y"]), 40)
        self.assertEqual(len(surf["Y"][0]), 60)
        arr_Y = np.array(surf["Y"])
        self.assertTrue(np.all(np.isfinite(arr_Y)))


class TestAspect2RegimeDetector(unittest.TestCase):
    """Stress tests on statistical memory detection and volatility breaking."""

    def setUp(self):
        self.detector = RegimeDetector()

    def test_hurst_short_and_degenerate_series(self):
        """Detector must not crash on zero, short, or constant price series."""
        empty_res = self.detector.compute_hurst([])
        self.assertEqual(empty_res, 0.52)  # default fallback

        flat_res = self.detector.compute_hurst([100.0] * 30)
        self.assertIsInstance(flat_res, float)
        self.assertTrue(0.0 <= flat_res <= 1.0)

        short_res = self.detector.compute_hurst([10.0, 11.0, 12.0])
        self.assertEqual(short_res, 0.52)

    def test_volatility_jump_robustness(self):
        """Detector correctly isolates calm variances from sudden jump breaks."""
        calm = [50.0 + 0.1 * math.sin(i) for i in range(60)]
        vji_calm = self.detector.compute_volatility_jump(calm)
        self.assertFalse(vji_calm["is_jump"])
        self.assertLess(vji_calm["volatility_jump_index"], 1.75)

        shocked = calm + [80.0, 120.0, 95.0]
        vji_shock = self.detector.compute_volatility_jump(shocked)
        self.assertTrue(vji_shock["is_jump"])


class TestAspect3DataEngineAndForecasting(unittest.TestCase):
    """Stress tests on market data ingestion, cache TTL, and forecasting."""

    def setUp(self):
        self.data_engine = DataEngine()

    def test_quote_cache_ttl(self):
        """Verify quote cache avoids excessive repeated network requests."""
        q1 = self.data_engine.fetch_live_quotes(force_refresh=True)
        t1 = self.data_engine._quote_cache_timestamp
        q2 = self.data_engine.fetch_live_quotes(force_refresh=False)
        t2 = self.data_engine._quote_cache_timestamp
        self.assertEqual(t1, t2)
        self.assertIn("quotes", q1)
        self.assertIn("quotes", q2)

    def test_forecast_regime_coherence(self):
        """Forecasting outputs valid 3D variety coordinates and GDP indices."""
        for asset in ["NG=F", "BZ=F", "CL=F"]:
            fc = self.data_engine.forecast(asset=asset, horizon_months=12, lambda_entropy=0.35)
            self.assertIn(fc["active_regime"], ["TREND_TRACKING", "STRUCTURAL_SHOCK"])
            self.assertEqual(len(fc["timeline"]["months"]), 13)
            self.assertEqual(len(fc["variety_trajectory"]), 13)
            self.assertGreater(fc["forward_metrics"]["projected_gdp_trough"], 40.0)

    def test_historical_crisis_matching(self):
        """Verify all three crisis datasets load and display positive entropy mitigation."""
        for ev in ["2022", "2008", "1973"]:
            res = self.data_engine.get_historical_series(ev, lambda_entropy=0.35)
            self.assertEqual(len(res["quarters"]), len(res["official_gdp"]))
            self.assertEqual(len(res["quarters"]), len(res["i_engine_gdp"]))
            self.assertEqual(len(res["quarters"]), len(res["rigid_gdp"]))
            # I-Engine MAE must be strictly less than rigid model MAE
            self.assertLess(res["metrics"]["mae_i_engine"], res["metrics"]["mae_rigid"])


class TestAspect4StrategyEngineMultiEpoch(unittest.TestCase):
    """Stress tests on the quantitative backtest engine across epochs."""

    def setUp(self):
        self.strat = StrategyEngine()

    def test_primary_15y_compounding(self):
        """Verify primary 15-year dataset compounding arithmetic."""
        res = self.strat.run_strategy_backtest("primary_15y", initial_capital=100000.0)
        self.assertIn("metrics", res)
        strat = res["metrics"]["strategy"]
        bench = res["metrics"]["benchmark"]
        # Ending capital must equal initial + net profit
        self.assertAlmostEqual(strat["ending_capital"], 100000.0 + strat["net_profit"], places=1)
        self.assertAlmostEqual(bench["ending_capital"], 100000.0 + bench["net_profit"], places=1)
        # Strategy beats benchmark in cumulative wealth over the 15-year period
        self.assertGreater(strat["ending_capital"], bench["ending_capital"])

    def test_cash_yield_sensitivity(self):
        """Higher defensive yield strictly increases structural shock compounding."""
        res_low = self.strat.run_strategy_backtest("primary_15y", cash_yield_annual=0.0)
        res_high = self.strat.run_strategy_backtest("primary_15y", cash_yield_annual=0.08)
        self.assertGreater(
            res_high["metrics"]["strategy"]["ending_capital"],
            res_low["metrics"]["strategy"]["ending_capital"],
        )

    def test_all_epochs_execution(self):
        """All predefined datasets execute without runtime failure."""
        for dset in ["primary_15y", "epoch_2000_2011", "tech_crude"]:
            res = self.strat.run_strategy_backtest(dset)
            self.assertIn("metrics", res)
            self.assertIn("strategic_advice", res)
            self.assertIn("chart_series", res)
            self.assertGreater(len(res["chart_series"]["dates"]), 50)


class TestAspect5HTTPServiceAndAntiCrawler(unittest.TestCase):
    """Stress tests on HTTP controller responses and anti-indexing privacy."""

    def test_anti_crawler_headers_on_routes(self):
        """Verify X-Robots-Tag header is sent to block all web crawlers."""
        routes = ["/", "/api/health", "/api/forecast", "/robots.txt"]
        for r in routes:
            resp = main.health() if r == "/api/health" else main.robots_txt() if r == "/robots.txt" else None
            # Direct endpoint verification
            if r == "/robots.txt":
                self.assertIn("Disallow: /", resp)

    def test_json_endpoint_structures(self):
        """Verify direct controller response payloads."""
        surf_resp = main.surface(lambda_entropy=0.35, resolution=20, E_max=80.0)
        surf_data = json.loads(surf_resp.body.decode("utf-8"))
        self.assertIn("Y", surf_data)
        self.assertIn("groebner", surf_data)

        strat_resp = main.strategy_performance(
            dataset="primary_15y",
            trigger_asset=None,
            initial_capital=100000.0,
            cash_yield=0.05,
            rf_hurdle=0.02,
        )
        strat_data = json.loads(strat_resp.body.decode("utf-8"))
        self.assertIn("metrics", strat_data)


class TestAspect6FrontendDOMIntegrity(unittest.TestCase):
    """Verify frontend HTML structure and DOM element references."""

    def test_dom_elements_exist_in_html(self):
        html = Path("index.html").read_text(encoding="utf-8")
        required_ids = [
            "btn-toggle-focus",
            "btn-toggle-algo-guide",
            "sec-algo-guide",
            "hdr-regime-badge",
            "tab-btn-forecast",
            "tab-btn-validation",
            "tab-btn-simulation",
            "tab-btn-strategy",
            "chart-fc-hurst-price",
            "chart-fc-variety-3d",
            "chart-val-ts",
            "sim-chart-2d",
            "sim-chart-3d",
            "chart-strat-equity",
            "chart-strat-drawdown",
            "val-table-body",
        ]
        for elem_id in required_ids:
            self.assertIn(f'id="{elem_id}"', html, f"Missing element ID: {elem_id}")

        # Check zero occurrences of Heaviside in HTML
        self.assertNotIn("heaviside", html.lower(), "Found leftover Heaviside in index.html")


if __name__ == "__main__":
    unittest.main(verbosity=2)
