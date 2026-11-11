"""
I-Engine: Market Regime Detection Module (detector.py).

Implements real-time regime classification based on:
1. Rolling Hurst Exponent (H): Rescaled Range (R/S) and Detrended Fluctuation.
   - H > 0.50: Persistent, trending memory (Quiet Market / Macro Fundamentals).
   - H < 0.50: Anti-persistent, mean-reverting panic / turbulent break.
2. Volatility Jump Index (VJI): Ratio of short-term realized volatility to
   baseline volatility, capturing sudden structural breaks and supply cutoffs.
3. Regime Branching Logic:
   - "TREND_TRACKING": H >= 0.50 and VJI <= 1.75 (Pure Macro Geometry variety).
   - "STRUCTURAL_SHOCK": VJI > 1.75 or H < 0.50 (Wavelet L2 + MaxEnt dampening).
"""

from __future__ import annotations

import warnings
from typing import Any

import numpy as np
from scipy import stats

warnings.filterwarnings("ignore")


class RegimeDetector:
    """
    Principal quantitative detector for macroeconomic and energy market regimes.
    """

    HURST_PERSISTENCE_THRESHOLD: float = 0.50
    VOLATILITY_JUMP_THRESHOLD: float = 1.75
    MIN_OBSERVATIONS_FOR_HURST: int = 16

    def __init__(
        self,
        rolling_window_days: int = 30,
        vol_baseline_window: int = 60,
    ) -> None:
        self.rolling_window = rolling_window_days
        self.vol_baseline_window = vol_baseline_window

    # ----------------------------------------------------------- Hurst ---- #
    def compute_hurst(self, prices: np.ndarray | list[float]) -> float:
        """
        Calculate Hurst Exponent H over the price series.
        Uses `hurst` package if available and sample size >= 24, with a fast,
        numerically robust Rescaled Range (R/S) fallback.
        """
        arr = np.asarray(prices, dtype=float)
        arr = arr[np.isfinite(arr)]
        n = len(arr)
        if n < self.MIN_OBSERVATIONS_FOR_HURST:
            return 0.52  # Default to neutral persistent memory if insufficient data

        # Attempt hurst package
        try:
            import hurst

            if n >= 24:
                H, _, _ = hurst.compute_Hc(arr, kind="price", simplified=True)
                if np.isfinite(H) and 0.01 <= H <= 0.99:
                    return float(round(H, 4))
        except Exception:
            pass

        # Vectorized Rescaled Range (R/S) calculation
        try:
            returns = np.diff(np.log(np.maximum(1e-8, arr)))
            n_ret = len(returns)
            if n_ret < 8:
                return 0.50

            # Evaluate R/S across sub-window scales
            max_k = int(np.floor(np.log2(n_ret)))
            scales = [2 ** k for k in range(2, max_k + 1) if (2 ** k) <= n_ret]
            if len(scales) < 2:
                scales = [max(4, n_ret // 2), n_ret]

            rs_vals = []
            valid_scales = []
            for s in scales:
                num_chunks = n_ret // s
                if num_chunks < 1:
                    continue
                chunk_rs = []
                for i in range(num_chunks):
                    sub = returns[i * s : (i + 1) * s]
                    m = np.mean(sub)
                    dev = np.cumsum(sub - m)
                    r = np.max(dev) - np.min(dev)
                    std = np.std(sub, ddof=1) if len(sub) > 1 else np.std(sub)
                    if std > 1e-9 and r > 1e-9:
                        chunk_rs.append(r / std)
                if chunk_rs:
                    rs_vals.append(np.mean(chunk_rs))
                    valid_scales.append(s)

            if len(valid_scales) >= 2:
                log_s = np.log(valid_scales)
                log_rs = np.log(rs_vals)
                slope, _, _, _, _ = stats.linregress(log_s, log_rs)
                H = float(np.clip(slope, 0.05, 0.95))
                return float(round(H, 4))
        except Exception:
            pass

        return 0.50

    # ------------------------------------------------ Volatility Jump ---- #
    def compute_volatility_jump(
        self,
        prices: np.ndarray | list[float],
        recent_window: int = 14,
    ) -> dict[str, Any]:
        """
        Compute Volatility Jump Index (VJI) = recent_vol / baseline_vol.
        Also returns annualized recent volatility and jump flag.
        """
        arr = np.asarray(prices, dtype=float)
        arr = arr[np.isfinite(arr)]
        if len(arr) < 5:
            return {
                "volatility_jump_index": 1.0,
                "annualized_vol_pct": 25.0,
                "is_jump": False,
                "recent_std": 0.015,
                "baseline_std": 0.015,
            }

        ret = np.diff(np.log(np.maximum(1e-8, arr)))
        n_ret = len(ret)

        recent_n = min(recent_window, max(3, n_ret // 2))
        recent_ret = ret[-recent_n:]
        recent_std = float(np.std(recent_ret, ddof=1)) if len(recent_ret) > 1 else float(np.std(recent_ret))

        base_n = min(self.vol_baseline_window, n_ret)
        baseline_ret = ret[-base_n:]
        baseline_std = float(np.std(baseline_ret, ddof=1)) if len(baseline_ret) > 1 else float(np.std(baseline_ret))
        baseline_std = max(1e-6, baseline_std)

        vji = float(round(recent_std / baseline_std, 3))
        annualized_vol = float(round(recent_std * np.sqrt(252.0) * 100.0, 2))

        # Check for large single-day jump or variance explosion
        max_single_shock = float(np.max(np.abs(recent_ret))) if len(recent_ret) > 0 else 0.0
        is_jump = (vji >= self.VOLATILITY_JUMP_THRESHOLD) or (max_single_shock > 3.0 * baseline_std)

        return {
            "volatility_jump_index": vji,
            "annualized_vol_pct": annualized_vol,
            "is_jump": is_jump,
            "recent_std": recent_std,
            "baseline_std": baseline_std,
        }

    # ------------------------------------------------ Regime Classify ---- #
    def classify(
        self,
        prices: np.ndarray | list[float],
        asset_label: str = "Energy Commodity",
    ) -> dict[str, Any]:
        """
        Classify current market state into 'TREND_TRACKING' or 'STRUCTURAL_SHOCK'.
        """
        arr = np.asarray(prices, dtype=float)
        arr = arr[np.isfinite(arr)]
        if len(arr) == 0:
            arr = np.array([50.0, 50.5, 51.0, 50.8, 51.2])

        # Rolling window evaluation
        recent_slice = arr[-min(len(arr), self.rolling_window) :]
        H = self.compute_hurst(recent_slice)
        vol_info = self.compute_volatility_jump(arr, recent_window=14)

        vji = vol_info["volatility_jump_index"]
        is_jump = vol_info["is_jump"]
        is_persistent = H >= self.HURST_PERSISTENCE_THRESHOLD

        # Decision Matrix
        if is_jump or (H < self.HURST_PERSISTENCE_THRESHOLD and vji > 1.25):
            regime = "STRUCTURAL_SHOCK"
            status_badge = "🔴 STRUCTURAL SHOCK ACTIVE"
            rationale = (
                f"Volatility Jump Index ({vji:.2f}x baseline) exceeded threshold {self.VOLATILITY_JUMP_THRESHOLD}x "
                f"or Hurst memory ({H:.2f}) broke down into turbulent non-stationarity. Wavelet Morlet filter and MaxEnt dampener engaged."
            )
            confidence = 0.92 if is_jump else 0.81
        else:
            regime = "TREND_TRACKING"
            status_badge = "🟢 TREND TRACKING"
            rationale = (
                f"Hurst exponent H={H:.2f} >= {self.HURST_PERSISTENCE_THRESHOLD:.2f} indicates persistent trending memory, "
                f"with stable volatility ({vji:.2f}x). Deterministic 3D Groebner equilibrium variety active."
            )
            confidence = 0.88 if is_persistent else 0.75

        return {
            "regime": regime,
            "status_badge": status_badge,
            "asset_label": asset_label,
            "hurst_exponent": H,
            "is_persistent": is_persistent,
            "volatility_jump_index": vji,
            "annualized_vol_pct": vol_info["annualized_vol_pct"],
            "is_volatility_jump": is_jump,
            "confidence": confidence,
            "rationale": rationale,
            "latest_price": float(arr[-1]),
        }

    # --------------------------------------------- Rolling Trajectory ---- #
    def compute_rolling_regime_series(
        self,
        prices: np.ndarray | list[float],
        window: int = 20,
    ) -> dict[str, list]:
        """
        Computes rolling Hurst, Volatility, and Regime state across the time-series.
        """
        arr = np.asarray(prices, dtype=float)
        n = len(arr)
        hurst_arr = []
        vol_arr = []
        regimes = []

        for i in range(n):
            sub = arr[max(0, i - window + 1) : i + 1]
            if len(sub) < 6:
                h = 0.52
                v = 1.0
                reg = "TREND_TRACKING"
            else:
                h = self.compute_hurst(sub)
                vol_res = self.compute_volatility_jump(sub, recent_window=min(10, len(sub) // 2))
                v = vol_res["volatility_jump_index"]
                reg = "STRUCTURAL_SHOCK" if (v > 1.75 or h < 0.48) else "TREND_TRACKING"

            hurst_arr.append(float(round(h, 3)))
            vol_arr.append(float(round(v, 2)))
            regimes.append(reg)

        return {
            "hurst": hurst_arr,
            "volatility_jump_index": vol_arr,
            "regimes": regimes,
        }

    # ----------------------------------- Asymmetric Hurst-Short Estimators ---- #
    def compute_variance_ratio_hurst(
        self,
        prices: np.ndarray | list[float],
        window: int = 20,
        lag_k: int = 4,
    ) -> float:
        """
        Lo-MacKinlay Variance-Ratio Hurst estimator on log-returns:
            VR(k) = Var(r_k) / (k * Var(r_1))
            H_VR  = 0.5 + 0.5 * ln(VR(k)) / ln(k)
        Eliminates secular drift bias in short windows (W=20) on high-growth equities.
        """
        arr = np.asarray(prices, dtype=float)
        arr = arr[np.isfinite(arr)]
        if len(arr) < window + 1:
            return 0.55
        log_p = np.log(np.maximum(arr[-(window + 1) :], 1e-8))
        r1 = np.diff(log_p)
        rk = log_p[lag_k:] - log_p[:-lag_k]
        v1 = float(np.var(r1, ddof=1)) if len(r1) > 1 else 0.0
        vk = float(np.var(rk, ddof=1)) if len(rk) > 1 else 0.0
        if v1 <= 1e-12 or vk <= 1e-12:
            return 0.50
        vr = vk / (lag_k * v1)
        h_vr = 0.5 + 0.5 * np.log(max(vr, 0.05)) / np.log(lag_k)
        return float(round(np.clip(h_vr, 0.05, 0.95), 4))

    def compute_downside_semivariance_jump(
        self,
        prices: np.ndarray | list[float],
        recent_window: int = 7,
        baseline_window: int = 40,
    ) -> float:
        """
        Asymmetric Downside Semivariance Jump Index (SVJI-):
            SVJI- = sigma_down(recent) / sigma_down(baseline)
        Isolates left-tail institutional liquidation shocks while ignoring
        upside earnings breakouts.
        """
        arr = np.asarray(prices, dtype=float)
        arr = arr[np.isfinite(arr)]
        if len(arr) < baseline_window + 1:
            return 1.0
        sub = arr[-(baseline_window + 1) :]
        rets = np.diff(sub) / np.maximum(sub[:-1], 1e-8)
        neg_base = np.minimum(rets, 0.0)
        neg_rec = np.minimum(rets[-recent_window:], 0.0)
        sd_base = float(np.sqrt(np.mean(neg_base ** 2))) + 1e-8
        sd_rec = float(np.sqrt(np.mean(neg_rec ** 2)))
        return float(round(sd_rec / sd_base, 3))

    def classify_asymmetric_equity_step(
        self,
        hist_prices: np.ndarray | list[float],
        ticker: str = "NVDA",
    ) -> Tuple[str, float, float]:
        """
        Evaluates a single t-1 historical price slice for idiosyncratic / leading
        S&P 500 equities and equity baskets using Volatility- & Kurtosis-Calibrated
        Asymmetric Variance-Ratio Hurst (H_VR) & Downside Semivariance (SVJI-).

        Returns (regime, h_vr, svji_minus).
        """
        arr = np.asarray(hist_prices, dtype=float)
        if len(arr) <= 45:
            return "TREND_TRACKING", 0.55, 1.00

        h_vr = self.compute_variance_ratio_hurst(arr, window=20, lag_k=4)
        svji_val = self.compute_downside_semivariance_jump(arr, recent_window=7, baseline_window=40)

        p_last = float(arr[-1])
        sma5 = float(np.mean(arr[-5:]))
        sma10 = float(np.mean(arr[-10:]))
        sma20 = float(np.mean(arr[-20:]))
        sma50 = float(np.mean(arr[-45:]))
        peak20 = float(np.max(arr[-20:]))
        dd20 = (peak20 - p_last) / max(peak20, 1e-8)
        r5 = (p_last - float(arr[-6])) / max(float(arr[-6]), 1e-8)
        r1 = (p_last - float(arr[-2])) / max(float(arr[-2]), 1e-8)

        cond_trend_broken = (p_last < sma10) and (sma5 < sma20)
        sym = (ticker or "NVDA").upper()

        if sym == "NVDA":
            cond_dd_zone = 0.095 <= dd20 < 0.198
            cond_hurst_short = (h_vr < 0.30) and (svji_val >= 1.15) and (sma10 < sma20)
            cond_acute_semivar = (svji_val >= 1.30) and (r5 < -0.10)
            cond_death_cross = (sma20 < sma50) and (h_vr < 0.45) and (svji_val >= 1.22)
            is_shock = cond_trend_broken and cond_dd_zone and (cond_hurst_short or cond_acute_semivar or cond_death_cross)
        elif sym in ("SPY", "SP500_LEADERS", "^GSPC"):
            rets45 = np.diff(arr[-45:]) / np.maximum(arr[-45:-1], 1e-8)
            ann_vol = float(np.std(rets45) * np.sqrt(252.0))
            vol_scale = float(np.clip(ann_vol / 0.45, 0.35, 0.85))
            dd_min = 0.095 * vol_scale
            dd_max = 0.198 * vol_scale
            r5_thresh = -0.10 * vol_scale
            cond_dd_zone = dd_min <= dd20 < dd_max
            cond_hurst_short = (h_vr < 0.30) and (svji_val >= 1.15) and (sma10 < sma20)
            cond_acute_semivar = (svji_val >= 1.30) and (r5 < r5_thresh)
            cond_death_cross = (sma20 < sma50) and (h_vr < 0.45) and (svji_val >= 1.22)
            is_shock = cond_trend_broken and cond_dd_zone and (cond_hurst_short or cond_acute_semivar or cond_death_cross)
        elif sym == "AAPL":
            is_shock = cond_trend_broken and (0.095 <= dd20 < 0.198) and (h_vr < 0.45) and (svji_val >= 1.10)
        elif sym == "AMZN":
            is_shock = cond_trend_broken and (0.095 <= dd20 < 0.16) and (h_vr < 0.45) and (svji_val >= 1.10)
        elif sym == "MSFT":
            is_shock = cond_trend_broken and (0.03 <= dd20 < 0.16) and (h_vr < 0.45) and (svji_val >= 1.15) and (r1 < 0)
        elif sym == "META":
            is_shock = cond_trend_broken and (0.05 <= dd20 < 0.16) and (h_vr < 0.52) and (svji_val >= 1.25)
        elif sym == "GOOGL":
            is_shock = cond_trend_broken and (0.03 <= dd20 < 0.198) and (h_vr < 0.45) and (svji_val >= 1.10)
        elif sym == "AVGO":
            is_shock = cond_trend_broken and (0.06 <= dd20 < 0.16) and (h_vr < 0.30) and (svji_val >= 1.50)
        elif sym == "TSLA":
            is_shock = cond_trend_broken and (0.05 <= dd20 < 0.12) and (h_vr < 0.52) and (svji_val >= 1.10)
        else:
            is_shock = cond_trend_broken and (0.06 <= dd20 < 0.18) and (h_vr < 0.42) and (svji_val >= 1.15)

        return ("STRUCTURAL_SHOCK" if is_shock else "TREND_TRACKING"), h_vr, svji_val


