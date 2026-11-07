"""
Comprehensive Test Suite for I-Engine: Macroeconomic Geometry & Decomposition
Testing all mathematical routines, NumPy graph generation arrays, regime detection,
data forecasting, and strategy backtesting.
"""

import json
import unittest
import numpy as np
import pandas as pd

from engine import IEngine, MacroParams, ShockParams
from detector import RegimeDetector
from data_engine import DataEngine
from strategy_engine import StrategyEngine
import main


class TestIEngineNumPyGraphs(unittest.TestCase):
    """Test NumPy numerical generation for 2D curves and 3D surface varieties."""

    def setUp(self):
        self.engine = IEngine()

    def test_time_grid(self):
        t = self.engine.time_grid()
        self.assertIsInstance(t, np.ndarray)
        self.assertEqual(t[0], 0.0)
        self.assertEqual(t[-1], 35.0)
        self.assertTrue(np.all(np.diff(t) > 0))  # strictly monotonic

    def test_morlet_wavelet_envelope(self):
        t = self.engine.time_grid()
        E = self.engine.morlet_wavelet_envelope(t)
        self.assertIsInstance(E, np.ndarray)
        self.assertEqual(len(E), len(t))
        self.assertTrue(np.all(E >= self.engine.shock.E_floor))
        self.assertTrue(np.all(np.isfinite(E)))

    def test_wavelet_smoothing(self):
        noisy_prices = [2.5, 3.8, 12.0, 45.0, 8.0, 3.1, 2.9]
        smoothed = self.engine.smooth_raw_series_wavelet(noisy_prices)
        self.assertEqual(len(smoothed), len(noisy_prices))
        self.assertTrue(np.all(smoothed >= 15.0))
        self.assertTrue(np.all(np.isfinite(smoothed)))

    def test_b_effective_maxent(self):
        E = np.array([20.0, 40.0, 80.0, 160.0])
        b_eff = self.engine.b_effective(E, lambda_entropy=0.35, E_base=20.0)
        self.assertEqual(len(b_eff), 4)
        # At baseline E=20, ratio=1, ln(1)=0 => b_eff == b_base
        self.assertAlmostEqual(b_eff[0], self.engine.macro.b_base, places=4)
        # Strictly decreasing with energy price spikes
        self.assertTrue(np.all(np.diff(b_eff) < 0))

    def test_equilibrium_output_vectorized(self):
        E = np.linspace(15.0, 100.0, 50)
        b_eff = self.engine.b_effective(E, lambda_entropy=0.35)
        Y = self.engine.equilibrium_output(E, b_eff, G=17.0)
        self.assertEqual(len(Y), 50)
        self.assertTrue(np.all(np.isfinite(Y)))

    def test_simulate_numpify_payload(self):
        sim = self.engine.simulate(A=35.0, sigma=4.0, lambda_entropy=0.35)
        self.assertIn("t", sim)
        self.assertIn("E_t", sim)
        self.assertIn("Y_rigid", sim)
        self.assertIn("Y_adaptive", sim)
        self.assertIn("metrics", sim)
        self.assertGreater(sim["metrics"]["loss_mitigation_pct"], 0.0)
        # Check all list serializations have equal lengths
        self.assertEqual(len(sim["t"]), len(sim["E_t"]))
        self.assertEqual(len(sim["t"]), len(sim["Y_rigid"]))
        self.assertEqual(len(sim["t"]), len(sim["Y_adaptive"]))

    def test_surface_meshgrid_generation(self):
        surf = self.engine.surface(lambda_entropy=0.35, n_E=40, n_G=30)
        self.assertEqual(len(surf["E"]), 40)
        self.assertEqual(len(surf["G"]), 30)
        # Y is a 2D matrix (list of lists) matching (n_G, n_E)
        self.assertEqual(len(surf["Y"]), 30)
        self.assertEqual(len(surf["Y"][0]), 40)
        # Verify finite values everywhere
        arr_Y = np.array(surf["Y"])
        self.assertTrue(np.all(np.isfinite(arr_Y)))


class TestRegimeDetector(unittest.TestCase):
    """Test Hurst exponent and volatility jump algorithms."""

    def setUp(self):
        self.detector = RegimeDetector()

    def test_hurst_trending_vs_mean_reverting(self):
        np.random.seed(42)
        # Trending series (cumulative sum of positive drift)
        trending = np.cumsum(np.random.normal(0.5, 0.2, 50)) + 50.0
        h_trend = self.detector.compute_hurst(trending)
        self.assertGreater(h_trend, 0.40)

        # Mean-reverting / stationary series
        stationary = np.sin(np.linspace(0, 20, 50)) + np.random.normal(0, 0.1, 50) + 10.0
        h_stat = self.detector.compute_hurst(stationary)
        self.assertIsInstance(h_stat, float)
        self.assertTrue(0.0 <= h_stat <= 1.0)

    def test_volatility_jump_spike(self):
        stable = [10.0 + 0.1 * (i % 2) for i in range(40)]
        vji_stable = self.detector.compute_volatility_jump(stable)["volatility_jump_index"]
        self.assertLess(vji_stable, 2.0)

        spiking = stable + [25.0, 50.0, 15.0]
        vji_spike = self.detector.compute_volatility_jump(spiking)["volatility_jump_index"]
        self.assertGreater(vji_spike, 1.5)


class TestDataEngineAndForecast(unittest.TestCase):
    """Test data engine forecasting and historical crisis curves."""

    def setUp(self):
        self.data_engine = DataEngine()

    def test_live_quotes(self):
        quotes_dict = self.data_engine.fetch_live_quotes()
        quotes = quotes_dict.get("quotes", quotes_dict)
        self.assertIn("NG=F", quotes)
        self.assertIn("BZ=F", quotes)
        self.assertIn("CL=F", quotes)

    def test_forecast_regime_trajectory(self):
        fc = self.data_engine.forecast(asset="NG=F", horizon_months=12, lambda_entropy=0.35)
        self.assertIn("active_regime", fc)
        self.assertIn("timeline", fc)
        self.assertIn("variety_trajectory", fc)
        self.assertEqual(len(fc["timeline"]["months"]), 13)
        self.assertEqual(len(fc["variety_trajectory"]), 13)
        self.assertTrue(all("E" in p and "G" in p and "Y" in p for p in fc["variety_trajectory"]))

    def test_historical_crisis_2022(self):
        hist = self.data_engine.get_historical_series("2022")
        self.assertIn("quarters", hist)
        self.assertIn("official_gdp", hist)
        self.assertIn("i_engine_gdp", hist)
        self.assertIn("rigid_gdp", hist)
        # Verify MAE improvement
        self.assertLess(hist["metrics"]["mae_i_engine"], hist["metrics"]["mae_rigid"])
        self.assertGreater(hist["metrics"]["mae_reduction_pct"], 30.0)


class TestStrategyEngineBacktest(unittest.TestCase):
    """Test quantitative strategy performance and metrics."""

    def setUp(self):
        self.strat = StrategyEngine()

    def test_strategy_primary_15y(self):
        res = self.strat.run_strategy_backtest(dataset_id="primary_15y")
        self.assertIn("metrics", res)
        perf_strat = res["metrics"]["strategy"]
        perf_bm = res["metrics"]["benchmark"]
        # Verify positive CAGR and strategy cumulative outperformance
        self.assertGreater(perf_strat["cagr_pct"], perf_bm["cagr_pct"])
        self.assertGreater(perf_strat["cum_return_pct"], perf_bm["cum_return_pct"])
        self.assertGreater(perf_strat["ending_capital"], perf_bm["ending_capital"])

    def test_strategy_out_of_sample_2000_2011(self):
        res = self.strat.run_strategy_backtest(dataset_id="epoch_2000_2011")
        self.assertIn("metrics", res)
        self.assertGreater(res["metrics"]["strategy"]["ending_capital"], 0.0)
        self.assertGreater(res["horizon"]["total_trading_days"], 2000)


class TestMainRoutesDirect(unittest.TestCase):
    """Direct functional testing of main.py controller handlers."""

    def test_health_route(self):
        h = main.health()
        self.assertEqual(h["status"], "ok")
        self.assertEqual(h["version"], "2.1.0")

    def test_robots_txt_route(self):
        txt = main.robots_txt()
        self.assertIn("Disallow: /", txt)

    def test_simulate_route(self):
        resp = main.simulate(A=30.0, sigma=4.0, lambda_entropy=0.35)
        data = json.loads(resp.body.decode("utf-8"))
        self.assertIn("E_t", data)
        self.assertIn("Y_adaptive", data)

    def test_surface_route(self):
        resp = main.surface(lambda_entropy=0.35, resolution=20, E_max=80.0)
        data = json.loads(resp.body.decode("utf-8"))
        self.assertIn("E", data)
        self.assertIn("G", data)
        self.assertIn("Y", data)

    def test_strategy_performance_route(self):
        resp = main.strategy_performance(
            dataset="primary_15y",
            trigger_asset=None,
            initial_capital=100000.0,
            cash_yield=0.05,
            rf_hurdle=0.02,
        )
        data = json.loads(resp.body.decode("utf-8"))
        self.assertIn("metrics", data)
        self.assertIn("strategy", data["metrics"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
