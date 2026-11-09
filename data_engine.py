"""
I-Engine: Real-Time Market Data Ingestion, Forward-Looking Forecasting,
and Historical Time-Series Validation with Regime-Switching Detection.
"""

from __future__ import annotations

import datetime as dt
import time
import warnings
from typing import Any

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)

from detector import RegimeDetector
from engine import IEngine

DEFAULT_FALLBACK_QUOTES: dict[str, dict[str, Any]] = {
    "NG=F": {
        "symbol": "NG=F",
        "name": "Henry Hub Natural Gas",
        "unit": "USD/MMBtu",
        "last_price": 2.85,
        "previous_close": 2.92,
        "change": -0.07,
        "change_pct": -2.40,
        "baseline_price": 2.60,
        "macro_weight": 0.40,
        "synthetic_history": [
            2.45, 2.48, 2.50, 2.52, 2.55, 2.58, 2.60, 2.62, 2.65, 2.68,
            2.70, 2.72, 2.75, 2.78, 2.80, 2.82, 2.85, 2.88, 2.90, 2.92,
            2.95, 2.91, 2.89, 2.87, 2.85, 2.84, 2.86, 2.88, 2.92, 2.85
        ],
    },
    "BZ=F": {
        "symbol": "BZ=F",
        "name": "Brent Crude Oil",
        "unit": "USD/bbl",
        "last_price": 74.85,
        "previous_close": 74.20,
        "change": 0.65,
        "change_pct": 0.88,
        "baseline_price": 68.0,
        "macro_weight": 0.50,
        "synthetic_history": [
            68.5, 69.0, 69.5, 70.1, 70.8, 71.2, 71.5, 72.0, 72.4, 72.8,
            73.1, 73.5, 74.0, 74.2, 74.5, 74.8, 75.0, 74.6, 74.2, 74.5,
            74.9, 75.1, 74.8, 74.5, 74.2, 74.0, 74.3, 74.6, 74.2, 74.85
        ],
    },
    "CL=F": {
        "symbol": "CL=F",
        "name": "WTI Crude Oil",
        "unit": "USD/bbl",
        "last_price": 70.92,
        "previous_close": 70.40,
        "change": 0.52,
        "change_pct": 0.74,
        "baseline_price": 65.0,
        "macro_weight": 0.45,
        "synthetic_history": [
            65.2, 65.8, 66.4, 67.0, 67.5, 68.1, 68.6, 69.0, 69.5, 69.8,
            70.2, 70.5, 70.8, 71.0, 71.2, 71.5, 71.2, 70.8, 70.5, 70.8,
            71.1, 71.4, 71.0, 70.6, 70.3, 70.1, 70.4, 70.7, 70.4, 70.92
        ],
    },
}

MACRO_INDICATORS: dict[str, Any] = {
    "cpi_inflation_pct": 2.8,
    "core_pce_pct": 2.6,
    "fed_funds_rate_pct": 4.85,
    "ecb_deposit_rate_pct": 3.25,
    "trend_gdp_growth_pct": 2.1,
    "as_of": "Q3-2026",
}

HISTORICAL_CRISES_SERIES: dict[str, dict[str, Any]] = {
    "2022_eu_gas": {
        "id": "2022_eu_gas",
        "title": "2022 EU Energy Crisis (Russian Gas Shock)",
        "region": "Euro Area / Germany",
        "benchmark": "ICE Dutch TTF Natural Gas (€/MWh)",
        "timeframe": "2021-Q1 to 2023-Q4 (12 Quarters)",
        "baseline_price": 18.0,
        "description": "Unprecedented 15x wholesale natural gas spike following pipeline curtailments. Real GDP avoided total collapse due to rapid LNG substitution and household demand response.",
        "quarters": [
            "2021Q1", "2021Q2", "2021Q3", "2021Q4",
            "2022Q1", "2022Q2", "2022Q3", "2022Q4",
            "2023Q1", "2023Q2", "2023Q3", "2023Q4"
        ],
        "prices": [18.5, 25.1, 47.8, 95.2, 101.4, 108.6, 235.0, 95.8, 53.4, 35.1, 33.8, 41.2],
        "multipliers": [1.03, 1.39, 2.66, 5.29, 5.63, 6.03, 13.06, 5.32, 2.97, 1.95, 1.88, 2.29],
        "official_gdp": [100.0, 100.2, 100.5, 100.3, 100.1, 99.8, 99.6, 99.7, 99.8, 100.1, 100.3, 100.5],
    },
    "2008_oil_spike": {
        "id": "2008_oil_spike",
        "title": "2008 Commodity Super-Spike & Global Financial Crisis",
        "region": "United States",
        "benchmark": "WTI Crude Oil ($/bbl)",
        "timeframe": "2007-Q1 to 2009-Q4 (12 Quarters)",
        "baseline_price": 58.0,
        "description": "WTI crude surged from $58 to $147/bbl in mid-2008 before crashing alongside the subprime banking panic.",
        "quarters": [
            "2007Q1", "2007Q2", "2007Q3", "2007Q4",
            "2008Q1", "2008Q2", "2008Q3", "2008Q4",
            "2009Q1", "2009Q2", "2009Q3", "2009Q4"
        ],
        "prices": [58.1, 65.0, 75.3, 90.6, 97.9, 124.0, 115.0, 58.7, 43.1, 59.6, 68.3, 76.2],
        "multipliers": [1.00, 1.12, 1.30, 1.56, 1.69, 2.14, 1.98, 1.01, 0.74, 1.03, 1.18, 1.31],
        "official_gdp": [100.0, 100.6, 101.2, 101.7, 101.4, 101.8, 100.7, 98.5, 96.0, 96.8, 97.2, 98.0],
    },
    "1973_opec": {
        "id": "1973_opec",
        "title": "1973 First Oil Crisis (OPEC Embargo)",
        "region": "United States",
        "benchmark": "Arabian Light / Posted Oil Price ($/bbl)",
        "timeframe": "1973-Q1 to 1975-Q4 (12 Quarters)",
        "baseline_price": 3.10,
        "description": "Arab oil embargo quadrupled posted crude from $3.10 to $12.00/bbl, generating stagflation and a -3.1% US real GDP trough.",
        "quarters": [
            "1973Q1", "1973Q2", "1973Q3", "1973Q4",
            "1974Q1", "1974Q2", "1974Q3", "1974Q4",
            "1975Q1", "1975Q2", "1975Q3", "1975Q4"
        ],
        "prices": [3.10, 3.25, 3.65, 5.12, 11.65, 11.65, 11.65, 11.85, 11.85, 12.10, 12.10, 12.30],
        "multipliers": [1.00, 1.05, 1.18, 1.65, 3.76, 3.76, 3.76, 3.82, 3.82, 3.90, 3.90, 3.97],
        "official_gdp": [100.0, 101.1, 100.9, 101.8, 100.9, 99.9, 99.0, 98.4, 97.5, 98.3, 99.9, 101.2],
    },
}


class DataEngine:
    """
    Data Ingestion, Forward-Looking Forecasting, and Historical Validation
    governed by the Regime-Switching Meta-Architecture.
    """

    CACHE_TTL_SECONDS: float = 45.0

    def __init__(
        self,
        engine: IEngine | None = None,
        detector: RegimeDetector | None = None,
    ) -> None:
        self.engine = engine or IEngine()
        self.detector = detector or RegimeDetector()
        self._quote_cache: dict[str, Any] = {}
        self._quote_cache_timestamp: float = 0.0

    # ---------------------------------------------------- Ingestion ---- #
    def fetch_live_quotes(self, force_refresh: bool = False) -> dict[str, Any]:
        now = time.time()
        if not force_refresh and (now - self._quote_cache_timestamp) < self.CACHE_TTL_SECONDS:
            if self._quote_cache:
                return self._quote_cache

        results: dict[str, Any] = {}
        data_source = "live_yahoo_finance"

        try:
            import yfinance as yf

            symbols = ["NG=F", "BZ=F", "CL=F"]
            for sym in symbols:
                fb = DEFAULT_FALLBACK_QUOTES[sym]
                try:
                    ticker = yf.Ticker(sym)
                    hist = ticker.history(period="35d")
                    if len(hist) >= 10:
                        close_series = hist["Close"].to_numpy(dtype=float)
                        last = float(close_series[-1])
                        prev = float(close_series[-2])
                        history_prices = [float(round(p, 3)) for p in close_series[-30:]]
                    else:
                        fast = ticker.fast_info
                        last = float(getattr(fast, "last_price", fb["last_price"]))
                        prev = float(getattr(fast, "previous_close", fb["previous_close"]))
                        history_prices = fb["synthetic_history"]

                    chg = last - prev
                    chg_pct = (chg / prev) * 100.0 if prev > 0 else 0.0

                    results[sym] = {
                        "symbol": sym,
                        "name": fb["name"],
                        "unit": fb["unit"],
                        "last_price": float(round(last, 3)),
                        "previous_close": float(round(prev, 3)),
                        "change": float(round(chg, 3)),
                        "change_pct": float(round(chg_pct, 2)),
                        "baseline_price": fb["baseline_price"],
                        "macro_weight": fb["macro_weight"],
                        "history_prices": history_prices,
                        "source": "live_api",
                    }
                except Exception:
                    results[sym] = {**fb, "history_prices": fb["synthetic_history"], "source": "calibrated_fallback"}

        except Exception as ex:
            data_source = f"fallback ({type(ex).__name__})"
            results = {
                k: {**v, "history_prices": v["synthetic_history"], "source": "calibrated_fallback"}
                for k, v in DEFAULT_FALLBACK_QUOTES.items()
            }

        payload = {
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            "source": data_source,
            "quotes": results,
            "macro_indicators": MACRO_INDICATORS,
        }
        self._quote_cache = payload
        self._quote_cache_timestamp = now
        return payload

    # --------------------------------------------------- Forecasting ---- #
    def forecast(
        self,
        asset: str = "NG=F",
        horizon_months: int = 12,
        lambda_entropy: float = 0.35,
        G_fiscal: float = 17.0,
    ) -> dict[str, Any]:
        """
        Real-Time Forecasting Endpoint (/api/forecast):
        1. Analyzes live price series using RegimeDetector (Hurst + Volatility Jump).
        2. If 'TREND_TRACKING': Projects deterministic Groebner baseline variety without entropy dampening.
        3. If 'STRUCTURAL_SHOCK': Projects Morlet wavelet decay and MaxEnt entropy adaptation.
        """
        horizon_months = max(6, min(24, int(horizon_months)))
        live_data = self.fetch_live_quotes()
        
        if asset in ("SHOCK_TEST", "CRISIS_SPIKE"):
            quote = {
                "symbol": "CRISIS_SPIKE",
                "name": "Simulated Energy Crisis Shock (+150%)",
                "unit": "USD Index",
                "last_price": 65.0,
                "previous_close": 28.0,
                "change": 37.0,
                "change_pct": 132.1,
                "baseline_price": 26.0,
                "macro_weight": 0.50,
                "history_prices": [
                    26.0, 26.2, 26.5, 27.0, 26.8, 27.2, 28.0, 31.0, 35.5, 42.0,
                    49.0, 58.0, 68.0, 75.0, 72.0, 68.0, 65.0, 62.0, 67.0, 71.0,
                    74.0, 70.0, 66.0, 64.0, 63.0, 66.0, 68.0, 65.0, 63.0, 65.0
                ],
            }
        else:
            quote = live_data["quotes"].get(asset, DEFAULT_FALLBACK_QUOTES.get(asset, DEFAULT_FALLBACK_QUOTES["NG=F"]))

        history_prices = quote.get("history_prices", DEFAULT_FALLBACK_QUOTES["NG=F"]["synthetic_history"])
        current_price = float(quote["last_price"])
        baseline_price = float(quote["baseline_price"])

        # Detect active regime
        regime_analysis = self.detector.classify(history_prices, asset_label=quote["name"])
        active_regime = regime_analysis["regime"]
        H = regime_analysis["hurst_exponent"]
        vji = regime_analysis["volatility_jump_index"]

        # Compute rolling Hurst and Volatility series for 2D overlay chart
        rolling_detector = self.detector.compute_rolling_regime_series(history_prices, window=14)

        # Build 12-month timeline
        n_steps = horizon_months + 1
        t_months = np.linspace(0.0, float(horizon_months), n_steps)
        now_dt = dt.datetime.now(dt.timezone.utc)
        month_labels = [
            (now_dt + dt.timedelta(days=int(m * 30.4375))).strftime("%Y-%m")
            for m in range(n_steps)
        ]

        price_ratio = max(1.05, current_price / baseline_price)

        if active_regime == "TREND_TRACKING":
            # Pure Macro-Geometry: Responsive to user-selected MaxEnt elasticity lambda
            E_t = np.full(n_steps, self.engine.shock.E_base * price_ratio)
            b_eff_arr = self.engine.b_effective(E_t, lambda_entropy=lambda_entropy, E_base=self.engine.shock.E_base)
            Y_arr = self.engine.equilibrium_output(E_t, b_eff_arr, G=G_fiscal)
            applied_lambda = lambda_entropy
            forecast_summary = f"Quiet Market: Deterministic Groebner Equilibrium Active (λ={lambda_entropy:.2f})"
        else:
            # Structural Shock Regime: Morlet Wavelet envelope + MaxEnt adaptation
            A = self.engine.shock.E_base * (price_ratio - 1.0)
            if A < 4.0:
                A = 16.0  # Simulated shock magnitude if near baseline
            dt_arr = t_months - 3.0  # shock peaks early in forecast
            sigma = 4.0
            envelope = np.exp(-(dt_arr ** 2) / (2.0 * sigma ** 2))
            carrier = np.cos(0.35 * dt_arr)
            E_t = np.maximum(15.0, self.engine.shock.E_base + A * envelope * carrier)

            b_eff_arr = self.engine.b_effective(E_t, lambda_entropy=lambda_entropy, E_base=self.engine.shock.E_base)
            Y_arr = self.engine.equilibrium_output(E_t, b_eff_arr, G=G_fiscal)
            applied_lambda = lambda_entropy
            forecast_summary = f"Shock Active: Morlet Wavelet + MaxEnt Dampener Engaged (λ={lambda_entropy:.2f})"

        # Also compute rigid comparison path (for reference)
        b_rigid = np.full_like(E_t, self.engine.macro.b_base)
        Y_rigid = self.engine.equilibrium_output(E_t, b_rigid, G=G_fiscal)

        y0 = self.engine.baseline_output()
        gdp_index_i_engine = np.array([self.engine.to_gdp_index((y - y0) / y0 * 100.0) for y in Y_arr])
        gdp_index_rigid = np.array([self.engine.to_gdp_index((y - y0) / y0 * 100.0) for y in Y_rigid])

        # 3D Groebner variety trajectory coordinates
        variety_trajectory = [
            {"E": float(round(e, 3)), "G": float(round(G_fiscal, 2)), "Y": float(round(y, 3)), "month": m}
            for e, y, m in zip(E_t, Y_arr, month_labels)
        ]

        # Python-accelerated 3D Variety Surface Mesh (Vectorized NumPy broadcasting)
        e_max = float(max(80.0, np.ceil(np.max(E_t) * 1.3 / 10.0) * 10.0))
        E_grid = np.linspace(15.0, e_max, 40)
        G_grid = np.linspace(10.0, 30.0, 25)
        EE, GG = np.meshgrid(E_grid, G_grid)
        beff_grid = self.engine.b_effective(EE, lambda_entropy=applied_lambda, E_base=self.engine.shock.E_base)
        ZZ_grid = self.engine.equilibrium_output(EE, beff_grid, G=GG)
        variety_surface_3d = {
            "x": np.round(E_grid, 2).tolist(),
            "y": np.round(G_grid, 2).tolist(),
            "z": np.round(ZZ_grid, 3).tolist(),
        }

        return {
            "asset": quote,
            "horizon_months": horizon_months,
            "regime_info": regime_analysis,
            "active_regime": active_regime,
            "forecast_summary": forecast_summary,
            "applied_lambda": applied_lambda,
            "G_fiscal": G_fiscal,
            "timeline": {
                "months": t_months.tolist(),
                "labels": month_labels,
                "E_projected": np.round(E_t, 3).tolist(),
                "b_eff": np.round(b_eff_arr, 4).tolist(),
                "Y_i_engine": np.round(Y_arr, 3).tolist(),
                "Y_rigid": np.round(Y_rigid, 3).tolist(),
                "gdp_index_i_engine": np.round(gdp_index_i_engine, 2).tolist(),
                "gdp_index_rigid": np.round(gdp_index_rigid, 2).tolist(),
            },
            "recent_market": {
                "prices": history_prices,
                "hurst_rolling": rolling_detector["hurst"],
                "volatility_jump_rolling": rolling_detector["volatility_jump_index"],
                "regimes_rolling": rolling_detector["regimes"],
            },
            "variety_trajectory": variety_trajectory,
            "variety_surface_3d": variety_surface_3d,
            "forward_metrics": {
                "current_price": current_price,
                "hurst_exponent": H,
                "volatility_jump_index": vji,
                "projected_gdp_trough": float(np.min(gdp_index_i_engine)),
                "rigid_gdp_trough": float(np.min(gdp_index_rigid)),
                "resilience_points_saved": float(np.round(np.min(gdp_index_i_engine) - np.min(gdp_index_rigid), 2)),
            },
        }

    # --------------------------------------------- Historical Validation ---- #
    def get_historical_series(
        self,
        event: str = "2022",
        lambda_entropy: float = 0.35,
    ) -> dict[str, Any]:
        """
        Historical Validator (/api/historical_series):
        Feeds official time-series prices through the Regime-Switching Engine.
        Returns:
          1. official_gdp: Official Ground Truth Real GDP
          2. rigid_gdp: Rigid Model Prediction (ignoring Regime Switcher & Entropy)
          3. i_engine_gdp: I-Engine Prediction (using Regime Switcher + Entropy)
        """
        aliases = {
            "2022": "2022_eu_gas",
            "2008": "2008_oil_spike",
            "1973": "1973_opec",
        }
        resolved = aliases.get(str(event).strip().lower(), str(event).strip().lower())
        if resolved not in HISTORICAL_CRISES_SERIES:
            resolved = "2022_eu_gas"

        crisis = HISTORICAL_CRISES_SERIES[resolved]
        quarters = crisis["quarters"]
        prices = crisis["prices"]
        multipliers = np.array(crisis["multipliers"], dtype=float)
        official_gdp = np.array(crisis["official_gdp"], dtype=float)

        E_base = self.engine.shock.E_base
        E_series = E_base * multipliers

        # 1. Rigid Model Prediction (ignoring regime switching & entropy mitigation)
        b_rigid = np.full_like(E_series, self.engine.macro.b_base)
        Y_rigid = self.engine.equilibrium_output(E_series, b_rigid)
        y0 = self.engine.baseline_output()
        rigid_gdp = np.array([self.engine.to_gdp_index((y - y0) / y0 * 100.0) for y in Y_rigid])

        # 2. I-Engine Prediction (with Regime Switcher + Morlet Wavelet Filter + MaxEnt)
        # Structural shock active when multiplier > 1.35
        regimes_history = ["STRUCTURAL_SHOCK" if m > 1.35 else "TREND_TRACKING" for m in multipliers]

        E_smoothed = self.engine.smooth_raw_series_wavelet(E_series)
        b_adaptive = self.engine.b_effective(E_smoothed, lambda_entropy=lambda_entropy, E_base=E_base)

        Y_i_engine = []
        for i, reg in enumerate(regimes_history):
            if reg == "STRUCTURAL_SHOCK":
                y_val = self.engine.equilibrium_output(E_smoothed[i], b_adaptive[i])
            else:
                y_val = self.engine.equilibrium_output(E_series[i], self.engine.macro.b_base)
            Y_i_engine.append(y_val)

        Y_i_engine = np.array(Y_i_engine)
        i_engine_gdp = np.array([self.engine.to_gdp_index((y - y0) / y0 * 100.0) for y in Y_i_engine])

        # Error metrics
        err_rigid = np.abs(rigid_gdp - official_gdp)
        err_i_engine = np.abs(i_engine_gdp - official_gdp)

        mae_rigid = float(np.mean(err_rigid))
        mae_i_engine = float(np.mean(err_i_engine))
        rmse_rigid = float(np.sqrt(np.mean((rigid_gdp - official_gdp) ** 2)))
        rmse_i_engine = float(np.sqrt(np.mean((i_engine_gdp - official_gdp) ** 2)))
        max_err_rigid = float(np.max(err_rigid))
        max_err_i_engine = float(np.max(err_i_engine))
        mae_reduction_pct = float((1.0 - mae_i_engine / mae_rigid) * 100.0) if mae_rigid > 0 else 0.0

        available_crises = [
            {"id": "2022", "key": "2022_eu_gas", "title": "2022 EU Energy Crisis (Gas Cutoff)"},
            {"id": "2008", "key": "2008_oil_spike", "title": "2008 Commodity Super-Spike & Financial Crisis"},
            {"id": "1973", "key": "1973_opec", "title": "1973 OPEC 1 Oil Embargo"},
        ]

        return {
            "event": event,
            "resolved_key": resolved,
            "title": crisis["title"],
            "region": crisis["region"],
            "benchmark": crisis["benchmark"],
            "timeframe": crisis["timeframe"],
            "description": crisis["description"],
            "quarters": quarters,
            "prices": prices,
            "multipliers": crisis["multipliers"],
            "regimes": regimes_history,
            "official_gdp": np.round(official_gdp, 2).tolist(),
            "rigid_gdp": np.round(rigid_gdp, 2).tolist(),
            "i_engine_gdp": np.round(i_engine_gdp, 2).tolist(),
            "err_rigid": np.round(err_rigid, 2).tolist(),
            "err_i_engine": np.round(err_i_engine, 2).tolist(),
            "metrics": {
                "mae_rigid": round(mae_rigid, 2),
                "mae_i_engine": round(mae_i_engine, 2),
                "rmse_rigid": round(rmse_rigid, 2),
                "rmse_i_engine": round(rmse_i_engine, 2),
                "max_err_rigid": round(max_err_rigid, 1),
                "max_err_i_engine": round(max_err_i_engine, 1),
                "mae_reduction_pct": round(mae_reduction_pct, 1),
                "official_trough": float(np.min(official_gdp)),
                "rigid_trough": float(np.min(rigid_gdp)),
                "i_engine_trough": float(np.min(i_engine_gdp)),
            },
            "available_crises": available_crises,
        }
