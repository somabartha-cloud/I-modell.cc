"""
I-Engine: Macroeconomic Geometry & Decomposition -- Mathematical Core.

Unified Regime-Switching Engine:
1. Trend-Tracking Regime (Pure Macro-Geometry):
   - Deterministic 3D Groebner variety:
     Y(t) = (a*M + h*G(t) - h*b_base*E(t)) / (h*(1-c) + a*k)
   - Rigid parameter: b_eff = b_base (No entropy mitigation).
2. Structural Shock Regime (Wavelet + MaxEnt):
   - L2 Wavelet Decomposition: Smooths chaotic market jumps into an
     analytical Morlet wavelet envelope E_shock(t).
   - Entropy-Adaptive Parameter (MaxEnt):
     b_eff(t) = b_base / (1.0 + lambda_entropy * ln(max(1.0, E_shock(t) / E_base)))
   - Dampened equilibrium trajectory Y(t).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from typing import Any

import numpy as np
import pandas as pd
from scipy import signal


@dataclass(frozen=True)
class MacroParams:
    """Structural (IS-LM type) parameters of the equilibrium variety."""
    c: float = 0.6        # marginal propensity to consume
    a: float = 0.5        # interest sensitivity of investment
    b_base: float = 1.2   # baseline energy-cost transmission coefficient
    G: float = 17.0       # government expenditure
    M: float = 100.0      # real money supply
    k: float = 0.5        # income sensitivity of money demand
    h: float = 1.0        # interest sensitivity of money demand

    @property
    def denominator(self) -> float:
        return self.h * (1.0 - self.c) + self.a * self.k


@dataclass(frozen=True)
class ShockParams:
    """Wavelet energy-shock parameters."""
    A: float = 30.0        # shock magnitude (E-index points)
    sigma: float = 4.0     # shock duration (Gaussian envelope width, quarters)
    t0: float = 19.0       # shock centre
    omega: float = 0.3     # carrier frequency
    E_base: float = 20.0   # steady-state energy cost index
    E_floor: float = 15.0  # lower admissible bound of E(t)


# Benchmark data from "Backtesting-I modell.docx"
HISTORICAL_SHOCKS: list[dict[str, Any]] = [
    {"id": 1, "event": "OPEC 1 Oil Crisis", "year": 1973, "multiplier": 4.0,
     "gdp_trough_index": 97.5, "report_rigid": 82.0, "report_adaptive": 98.1},
    {"id": 2, "event": "OPEC 2 Oil Crisis", "year": 1979, "multiplier": 3.0,
     "gdp_trough_index": 98.0, "report_rigid": 88.0, "report_adaptive": 98.6},
    {"id": 3, "event": "Gulf War Shock", "year": 1990, "multiplier": 2.7,
     "gdp_trough_index": 98.5, "report_rigid": 90.0, "report_adaptive": 98.8},
    {"id": 4, "event": "Energy Price Spike", "year": 2000, "multiplier": 1.4,
     "gdp_trough_index": 99.5, "report_rigid": 97.6, "report_adaptive": 99.6},
    {"id": 5, "event": "Oil Price Explosion", "year": 2008, "multiplier": 1.6,
     "gdp_trough_index": 98.0, "report_rigid": 96.2, "report_adaptive": 99.5},
    {"id": 6, "event": "Fukushima LNG Shock", "year": 2011, "multiplier": 1.8,
     "gdp_trough_index": 98.2, "report_rigid": 95.2, "report_adaptive": 99.3},
    {"id": 7, "event": "Texas Freeze (Gas)", "year": 2021, "multiplier": 9.2,
     "gdp_trough_index": 99.0, "report_rigid": 50.8, "report_adaptive": 96.1},
    {"id": 8, "event": "China Coal Crisis", "year": 2021, "multiplier": 2.5,
     "gdp_trough_index": 98.8, "report_rigid": 91.0, "report_adaptive": 98.9},
    {"id": 9, "event": "EU Gas Crisis", "year": 2022, "multiplier": 15.0,
     "gdp_trough_index": 99.6, "report_rigid": 40.0, "report_adaptive": 93.1},
    {"id": 10, "event": "Red Sea Shipping Shock", "year": 2023, "multiplier": 1.3,
     "gdp_trough_index": 99.8, "report_rigid": 98.4, "report_adaptive": 99.8},
]

TRANSMISSION_SLOPE: float = 6.0
GDP_INDEX_FLOOR: float = 40.0
BACKTEST_SIGMA: float = 4.0


class IEngine:
    """
    Unified Mathematical Engine supporting both Trend-Tracking and
    Structural-Shock regimes over the 3D Groebner macroeconomic variety.
    """

    T_MIN: float = 0.0
    T_MAX: float = 35.0
    T_STEP: float = 0.25
    LAMBDA_ADAPTIVE: float = 0.35

    def __init__(self, macro: MacroParams | None = None, shock: ShockParams | None = None) -> None:
        self.macro = macro or MacroParams()
        self.shock = shock or ShockParams()

    # ----------------------------------------------------------- Pillars ---- #
    def time_grid(self) -> np.ndarray:
        n = int(round((self.T_MAX - self.T_MIN) / self.T_STEP)) + 1
        return np.linspace(self.T_MIN, self.T_MAX, n)

    def morlet_wavelet_envelope(
        self,
        t: np.ndarray,
        shock: ShockParams | None = None,
    ) -> np.ndarray:
        """
        L2 Wavelet Decomposition:
        E_shock(t) = max(E_floor, E_base + A * exp(-(t-t0)^2 / 2 sigma^2) * cos(omega (t-t0)))
        """
        s = shock or self.shock
        sigma = max(float(s.sigma), 1e-9)
        dt = np.asarray(t, dtype=float) - s.t0
        envelope = np.exp(-(dt ** 2) / (2.0 * sigma ** 2))
        carrier = np.cos(s.omega * dt)
        raw = s.E_base + s.A * envelope * carrier
        return np.maximum(s.E_floor, raw)

    def smooth_raw_series_wavelet(self, raw_prices: np.ndarray | list[float]) -> np.ndarray:
        """
        Smooth chaotic raw market price data into an L2 Morlet-filtered envelope
        to prevent equation explosion and isolate structural energy trend.
        """
        arr = np.asarray(raw_prices, dtype=float)
        n = len(arr)
        if n < 4:
            return arr

        # Gaussian-Morlet smoothing filter in discrete domain
        try:
            window_len = min(7, n if n % 2 != 0 else n - 1)
            if window_len >= 3:
                # Savitzky-Golay / Morlet kernel filter
                smoothed = signal.savgol_filter(arr, window_length=window_len, polyorder=2)
                return np.maximum(15.0, smoothed)
        except Exception:
            pass

        # Exponential fallback filter
        smoothed = pd.Series(arr).ewm(span=3, adjust=False).mean().to_numpy()
        return np.maximum(15.0, smoothed)

    def b_effective(
        self,
        E: np.ndarray,
        lambda_entropy: float,
        E_base: float | None = None,
    ) -> np.ndarray:
        """
        MaxEnt Adaptive Parameter:
        b_eff = b_base / (1 + lambda * ln(max(1, E / E_base)))
        """
        e_base = self.shock.E_base if E_base is None else E_base
        ratio = np.maximum(1.0, np.asarray(E, dtype=float) / e_base)
        return self.macro.b_base / (1.0 + lambda_entropy * np.log(ratio))

    def equilibrium_output(
        self,
        E: np.ndarray,
        b_eff: np.ndarray | float,
        G: np.ndarray | float | None = None,
    ) -> np.ndarray:
        """
        Groebner equilibrium variety:
        Y = (a*M + h*G - h*b_eff*E) / (h*(1-c) + a*k)
        """
        m = self.macro
        g = m.G if G is None else G
        return (m.a * m.M + m.h * np.asarray(g, dtype=float) - m.h * np.asarray(b_eff) * np.asarray(E)) / m.denominator

    def baseline_output(self) -> float:
        return float(self.equilibrium_output(self.shock.E_base, self.macro.b_base))

    # ----------------------------------------------- Regime Branching ---- #
    def evaluate_regime_trajectory(
        self,
        E_raw: np.ndarray | list[float],
        regime: str = "TREND_TRACKING",
        lambda_entropy: float = 0.35,
        G_fiscal: float | None = None,
    ) -> dict[str, Any]:
        """
        Evaluate macroeconomic trajectory according to active market regime:
        1. "TREND_TRACKING": Pure Groebner geometry, no wavelet envelope, b_eff = b_base.
        2. "STRUCTURAL_SHOCK": L2 Wavelet Morlet filter + MaxEnt dampened parameter b_eff.
        """
        arr = np.asarray(E_raw, dtype=float)
        g = self.macro.G if G_fiscal is None else G_fiscal

        if regime == "TREND_TRACKING":
            # Pure deterministic variety: raw prices directly transmitted with constant b_base
            E_effective = arr
            b_eff = np.full_like(arr, self.macro.b_base)
            Y = self.equilibrium_output(E_effective, b_eff, G=g)
            entropy_applied = 0.0
        else:
            # Structural shock regime: smooth chaotic spikes and engage MaxEnt dampener
            E_effective = self.smooth_raw_series_wavelet(arr)
            b_eff = self.b_effective(E_effective, lambda_entropy=lambda_entropy)
            Y = self.equilibrium_output(E_effective, b_eff, G=g)
            entropy_applied = lambda_entropy

        y0 = self.baseline_output()
        gap_pct = (Y - y0) / y0 * 100.0
        gdp_index = np.array([self.to_gdp_index(val) for val in gap_pct])

        return {
            "regime": regime,
            "E_raw": arr.tolist(),
            "E_effective": np.round(E_effective, 3).tolist(),
            "b_eff": np.round(b_eff, 4).tolist(),
            "Y": np.round(Y, 3).tolist(),
            "gdp_index": np.round(gdp_index, 2).tolist(),
            "entropy_applied": entropy_applied,
        }

    # -------------------------------------------------------- Groebner ---- #
    def groebner_basis(self, b: float | None = None) -> dict[str, Any]:
        """Reduced Groebner basis in Q[r, Y, E, G] under lex r > Y > E > G."""
        m = self.macro
        b_val = m.b_base if b is None else b
        F = lambda x: Fraction(x).limit_denominator(10 ** 9)
        variables = ["r", "Y", "E", "G"]
        rows = [
            [F(m.a), F(m.h * (1 - m.c)), F(m.h * b_val), F(-m.h), F(0)],
            [F(-1), F(m.k), F(0), F(0), F(-m.M)],
        ]
        lead_col, n_cols = 0, len(rows[0])
        for i in range(len(rows)):
            while lead_col < n_cols - 1 and all(rows[j][lead_col] == 0 for j in range(i, len(rows))):
                lead_col += 1
            if lead_col >= n_cols - 1:
                break
            pivot = next(j for j in range(i, len(rows)) if rows[j][lead_col] != 0)
            rows[i], rows[pivot] = rows[pivot], rows[i]
            lc = rows[i][lead_col]
            rows[i] = [v / lc for v in rows[i]]
            for j in range(len(rows)):
                if j != i and rows[j][lead_col] != 0:
                    factor = rows[j][lead_col]
                    rows[j] = [vj - factor * vi for vj, vi in zip(rows[j], rows[i])]
            lead_col += 1

        def fmt(row: list[Fraction]) -> str:
            terms: list[str] = []
            for coef, var in zip(row, variables + [""]):
                if coef == 0:
                    continue
                val = float(coef)
                sign = "-" if val < 0 else "+"
                mag = abs(val)
                body = f"{mag:.4g}" if (var == "" or abs(mag - 1) > 1e-12) else ""
                body = f"{body}{'·' if body and var else ''}{var}"
                terms.append(f"{sign} {body}")
            s = " ".join(terms).lstrip("+ ").strip()
            return (s if not s.startswith("- ") else "-" + s[2:]) + " = 0"

        return {
            "ordering": "lex r > Y > E > G",
            "generators": [
                f"{m.h * (1 - m.c):.4g}·Y + {m.a:.4g}·r + {m.h * b_val:.4g}·E - {m.h:.4g}·G = 0",
                f"{m.k:.4g}·Y - r - {m.M:.4g} = 0",
            ],
            "basis": [fmt(r) for r in rows],
            "elimination_ideal": fmt(rows[-1]),
            "b_used": b_val,
        }

    # ------------------------------------------------------ Simulation ---- #
    def simulate(self, A: float, sigma: float, lambda_entropy: float) -> dict[str, Any]:
        shock = replace(self.shock, A=float(A), sigma=float(sigma))
        t = self.time_grid()
        E = self.morlet_wavelet_envelope(t, shock)
        b_rigid = np.full_like(E, self.macro.b_base)
        b_adapt = self.b_effective(E, lambda_entropy, shock.E_base)
        Y_rigid = self.equilibrium_output(E, b_rigid)
        Y_adapt = self.equilibrium_output(E, b_adapt)
        Y0 = self.baseline_output()

        dev = E - shock.E_base
        l2_energy = float(np.trapezoid(dev ** 2, t)) if hasattr(np, "trapezoid") else float(np.trapz(dev ** 2, t))

        i_r, i_a = int(np.argmin(Y_rigid)), int(np.argmin(Y_adapt))
        loss_r = float(np.sum(np.maximum(0.0, Y0 - Y_rigid)) * self.T_STEP)
        loss_a = float(np.sum(np.maximum(0.0, Y0 - Y_adapt)) * self.T_STEP)

        return {
            "params": {"A": A, "sigma": sigma, "lambda_entropy": lambda_entropy,
                       **{k: v for k, v in asdict(shock).items() if k not in ("A", "sigma")}},
            "t": t.tolist(),
            "E_t": E.tolist(),
            "b_eff": b_adapt.tolist(),
            "Y_rigid": Y_rigid.tolist(),
            "Y_adaptive": Y_adapt.tolist(),
            "metrics": {
                "Y_baseline": Y0,
                "E_peak": float(E.max()),
                "b_eff_min": float(b_adapt.min()),
                "Y_rigid_trough": float(Y_rigid[i_r]),
                "Y_adaptive_trough": float(Y_adapt[i_a]),
                "t_trough": float(t[i_a]),
                "rigid_drawdown_pct": float((Y_rigid[i_r] - Y0) / Y0 * 100.0),
                "adaptive_drawdown_pct": float((Y_adapt[i_a] - Y0) / Y0 * 100.0),
                "cumulative_loss_rigid": loss_r,
                "cumulative_loss_adaptive": loss_a,
                "loss_mitigation_pct": float((1.0 - loss_a / loss_r) * 100.0) if loss_r > 1e-12 else 0.0,
                "shock_l2_energy": l2_energy,
            },
        }

    # --------------------------------------------------------- Surface ---- #
    def surface(
        self,
        lambda_entropy: float = LAMBDA_ADAPTIVE,
        n_E: int = 45,
        n_G: int = 35,
        E_range: tuple[float, float] = (15.0, 80.0),
        G_range: tuple[float, float] = (5.0, 35.0),
    ) -> dict[str, Any]:
        E_axis = np.linspace(*E_range, n_E)
        G_axis = np.linspace(*G_range, n_G)
        EE, GG = np.meshgrid(E_axis, G_axis)
        Y_adapt = self.equilibrium_output(EE, self.b_effective(EE, lambda_entropy), GG)
        Y_rigid = self.equilibrium_output(EE, self.macro.b_base, GG)
        return {
            "E": E_axis.tolist(),
            "G": G_axis.tolist(),
            "Y": Y_adapt.tolist(),
            "Y_rigid": Y_rigid.tolist(),
            "lambda_entropy": lambda_entropy,
            "G_current": self.macro.G,
            "groebner": self.groebner_basis(),
        }

    # -------------------------------------------------------- Backtest ---- #
    def _trough_pct(self, A: float, sigma: float, lambda_entropy: float) -> float:
        shock = replace(self.shock, A=A, sigma=sigma)
        E = self.morlet_wavelet_envelope(self.time_grid(), shock)
        Y = self.equilibrium_output(E, self.b_effective(E, lambda_entropy, shock.E_base))
        Y0 = self.baseline_output()
        return float((Y.min() - Y0) / Y0 * 100.0)

    @staticmethod
    def historical_shocks() -> pd.DataFrame:
        return pd.DataFrame(HISTORICAL_SHOCKS)

    def transmission_kappa(self) -> float:
        m, s = self.macro, self.shock
        gap_per_unit = 100.0 * m.h * m.b_base * s.E_base / (m.denominator * self.baseline_output())
        return TRANSMISSION_SLOPE / gap_per_unit

    def to_gdp_index(self, gap_pct: float) -> float:
        return max(GDP_INDEX_FLOOR, 100.0 + self.transmission_kappa() * gap_pct)

    def backtest(self, lambda_adaptive: float = LAMBDA_ADAPTIVE) -> dict[str, Any]:
        df = self.historical_shocks().copy()
        kappa = self.transmission_kappa()
        df["A"] = self.shock.E_base * (df["multiplier"] - 1.0)
        df["sigma_q"] = BACKTEST_SIGMA
        df["gap_rigid_pct"] = [self._trough_pct(A, BACKTEST_SIGMA, 0.0) for A in df["A"]]
        df["gap_adaptive_pct"] = [self._trough_pct(A, BACKTEST_SIGMA, lambda_adaptive) for A in df["A"]]
        df["pred_rigid"] = [self.to_gdp_index(g) for g in df["gap_rigid_pct"]]
        df["pred_adaptive"] = [self.to_gdp_index(g) for g in df["gap_adaptive_pct"]]

        y = df["gdp_trough_index"].to_numpy(float)
        df["err_rigid"] = (df["pred_rigid"] - y).abs()
        df["err_adaptive"] = (df["pred_adaptive"] - y).abs()
        df["report_err_rigid"] = (df["report_rigid"] - y).abs()
        df["report_err_adaptive"] = (df["report_adaptive"] - y).abs()
        df["winner"] = np.where(df["err_adaptive"] < df["err_rigid"], "Adaptive",
                                np.where(df["err_adaptive"] > df["err_rigid"], "Rigid", "Tie"))

        drop_rep = 100.0 - df["report_adaptive"]
        ln_m = np.log(df["multiplier"])
        with np.errstate(divide="ignore", invalid="ignore"):
            lam_req = (TRANSMISSION_SLOPE * (df["multiplier"] - 1.0) / drop_rep - 1.0) / ln_m
        df["lambda_implied_by_report"] = lam_req.where(np.isfinite(lam_req), None)

        mae_r, mae_a = float(df["err_rigid"].mean()), float(df["err_adaptive"].mean())
        rep_mae_r, rep_mae_a = float(df["report_err_rigid"].mean()), float(df["report_err_adaptive"].mean())
        rmse_r = float(np.sqrt(((df["pred_rigid"] - y) ** 2).mean()))
        rmse_a = float(np.sqrt(((df["pred_adaptive"] - y) ** 2).mean()))

        num_cols = ["A", "gap_rigid_pct", "gap_adaptive_pct", "pred_rigid", "pred_adaptive", "err_rigid",
                    "err_adaptive", "report_err_rigid", "report_err_adaptive"]
        df[num_cols] = df[num_cols].round(4)
        events = df.astype(object).where(pd.notna(df), None).to_dict(orient="records")

        return {
            "source": "Backtesting-I modell.docx",
            "lambda_rigid": 0.0,
            "lambda_adaptive": lambda_adaptive,
            "kappa": kappa,
            "transmission_slope": TRANSMISSION_SLOPE,
            "gdp_index_floor": GDP_INDEX_FLOOR,
            "mae_rigid": mae_r,
            "mae_adaptive": mae_a,
            "rmse_rigid": rmse_r,
            "rmse_adaptive": rmse_a,
            "max_err_rigid": float(df["err_rigid"].max()),
            "max_err_adaptive": float(df["err_adaptive"].max()),
            "mae_improvement_pct": float((1.0 - mae_a / mae_r) * 100.0) if mae_r > 0 else 0.0,
            "report_mae_rigid": rep_mae_r,
            "report_mae_adaptive": rep_mae_a,
            "report_mae_improvement_pct": float((1.0 - rep_mae_a / rep_mae_r) * 100.0) if rep_mae_r > 0 else 0.0,
            "adaptive_wins": int((df["winner"] == "Adaptive").sum()),
            "n_events": int(len(df)),
            "events": events,
            "methodology": self.backtest.__doc__.strip() if self.backtest.__doc__ else "",
        }
