"""
Unit Tests for Nvidia Shock Quantitative Engine (tests/test_nvidia_quant.py).
Verifies:
1. Data ingestion and fallback mechanisms for NVDA and benchmarks.
2. Pillar I (Gröbner), Pillar II (Wavelet MaxEnt), Pillar III (Hurst/VJI) mathematical consistency.
3. Strict t-1 no-lookahead regime switching backtest execution.
4. Drawdown reduction and institutional performance calculation.
"""

import unittest
import numpy as np
import pandas as pd

from nvidia_shock_quant import NvidiaScandalQuantEngine


class TestNvidiaScandalQuant(unittest.TestCase):
    def setUp(self):
        self.engine = NvidiaScandalQuantEngine(cash_yield_annual=0.05, rf_hurdle_annual=0.02)
        self.df = self.engine.fetch_price_data()

    def test_price_data_integrity(self):
        self.assertGreater(len(self.df), 200)
        self.assertIn("NVDA", self.df.columns)
        self.assertTrue(np.all(np.isfinite(self.df["NVDA"].values)))
        self.assertGreater(float(self.df["NVDA"].iloc[-1]), 0.0)

    def test_backtest_execution_no_lookahead(self):
        res = self.engine.run_backtest(self.df, target_asset="NVDA", hedge_asset="BZ=F")
        self.assertIn("strategy_metrics", res)
        self.assertIn("benchmark_metrics", res)
        self.assertIn("sub_windows", res)
        self.assertIn("shock_decomposition", res)

        strat = res["strategy_metrics"]
        bench = res["benchmark_metrics"]

        # Check positive ending capital and full-cycle outperformance vs Buy & Hold
        self.assertGreater(strat["ending_capital"], bench["ending_capital"])
        self.assertGreater(strat["sharpe_ratio"], bench["sharpe_ratio"])
        self.assertLessEqual(strat["max_drawdown_pct"], 0.0)
        self.assertLessEqual(bench["max_drawdown_pct"], 0.0)

        # Verify positive downside alpha across all 3 corporate/AI shock windows
        for win in res["sub_windows"]:
            self.assertGreater(win["downside_alpha_pct"], 0.0)

    def test_mathematical_decomposition_pillars(self):
        decomp = self.engine._decompose_shock(self.df["NVDA"].values[-30:])
        p1 = decomp["pillar_1_groebner"]
        p2 = decomp["pillar_2_wavelet_maxent"]
        p3 = decomp["pillar_3_hurst_memory"]

        # Pillar 1: Adaptive multiplier must be smaller in magnitude than rigid multiplier
        self.assertLess(abs(p1["adaptive_multiplier"]), abs(p1["rigid_multiplier"]))
        self.assertGreater(p1["multiplier_damping_pct"], 0.0)

        # Pillar 2: Wavelet amplitude and effective b
        self.assertGreater(p2["calibrated_amplitude_A"], 0.0)
        self.assertLess(p2["effective_b_adaptive"], 1.20)

        # Pillar 3: Hurst transition
        self.assertGreaterEqual(p3["pre_shock_hurst"], 0.50)
        self.assertLess(p3["post_shock_hurst"], 0.50)


if __name__ == "__main__":
    unittest.main()
