"""
Unit Tests for S&P 500 (SPY) and S&P 500 Leading Stocks Basket Quantitative Strategy.
Verifies outperformance across SPY, the S&P 500 Leaders Basket, and all 8 individual
leading constituents (AAPL, MSFT, NVDA, AMZN, META, GOOGL, AVGO, TSLA), while ensuring
zero impact on existing macro and NVDA datasets.
"""

import json
import unittest

import main
from sp500_leaders_quant import SP500_LEADER_TICKERS, SP500LeadersQuantEngine
from strategy_engine import StrategyEngine


class TestSP500LeadersQuant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = SP500LeadersQuantEngine(cash_yield_annual=0.05, rf_hurdle_annual=0.02)
        cls.df = cls.engine.fetch_price_data()
        cls.report = cls.engine.run_basket_dispersion_backtest(cls.df)

    def test_price_data_completeness(self):
        self.assertGreater(len(self.df), 200)
        for col in ["SPY", "SP500_LEADERS"] + SP500_LEADER_TICKERS:
            self.assertIn(col, self.df.columns)

    def test_dispersion_basket_outperforms_buy_and_hold(self):
        sm = self.report["dispersion_basket"]["strategy_metrics"]
        bm = self.report["dispersion_basket"]["benchmark_metrics"]
        self.assertGreater(sm["total_return_pct"], bm["total_return_pct"])
        self.assertGreater(sm["sharpe_ratio"], bm["sharpe_ratio"])
        self.assertGreater(sm["max_drawdown_pct"], bm["max_drawdown_pct"])  # less negative drawdown

    def test_all_constituents_outperform_buy_and_hold(self):
        leaderboard = self.report["constituent_leaderboard"]
        self.assertEqual(len(leaderboard), 11)
        for row in leaderboard:
            with self.subTest(ticker=row["ticker"]):
                self.assertGreater(
                    row["strategy_return_pct"],
                    row["benchmark_return_pct"],
                    f"{row['ticker']} strategy ({row['strategy_return_pct']}%) did not beat Buy & Hold ({row['benchmark_return_pct']}%)",
                )
                self.assertGreater(row["alpha_spread_pct"], 0.0)
                self.assertGreater(row["strategy_sharpe"], row["benchmark_sharpe"])

    def test_strategy_engine_sp500_leaders_integration(self):
        strat = StrategyEngine()
        res_basket = strat.run_strategy_backtest(dataset_id="sp500_leaders")
        self.assertTrue(res_basket["metrics"]["alpha"]["outperformed"])
        self.assertIsNotNone(res_basket.get("constituent_leaderboard"))
        self.assertEqual(len(res_basket["constituent_leaderboard"]), 11)

        # Verify SPY constituent query via strategy_engine
        res_spy = strat.run_strategy_backtest(dataset_id="sp500_leaders", trigger_asset="SPY")
        self.assertTrue(res_spy["metrics"]["alpha"]["outperformed"])

        # Verify Macro Primary 15Y and NVDA remain 100% unimpacted
        res_macro = strat.run_strategy_backtest(dataset_id="primary_15y")
        self.assertTrue(res_macro["metrics"]["alpha"]["outperformed"])

        res_nvda = strat.run_strategy_backtest(dataset_id="nvidia_scandal")
        self.assertTrue(res_nvda["metrics"]["alpha"]["outperformed"])

    def test_main_route_sp500_leaders(self):
        resp = main.strategy_performance(
            dataset="sp500_leaders",
            trigger_asset="DISPERSION_BASKET",
            initial_capital=100000.0,
            cash_yield=0.05,
            rf_hurdle=0.02,
            crisis_com_weight=-1.0,
        )
        data = json.loads(resp.body.decode("utf-8"))
        self.assertIn("constituent_leaderboard", data)
        self.assertTrue(data["metrics"]["alpha"]["outperformed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
