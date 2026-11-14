"""
S&P 500 Random-10 Walk-Forward Optimization & Monte Carlo Engine.

Serves both the FastAPI backend (`strategy_engine.py`) and generates a compact
JSON bundle (`sp500_wfo_mc_bundle.json`) for zero-backend Firebase static hosting.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
BUNDLE_PATH = BASE_DIR / "sp500_wfo_mc_bundle.json"

TICKER_NAMES = {
    "ABBV": "AbbVie Inc. (ABBV)",
    "CRM": "Salesforce Inc. (CRM)",
    "DIS": "The Walt Disney Co. (DIS)",
    "GS": "Goldman Sachs Group (GS)",
    "HD": "The Home Depot Inc. (HD)",
    "INTU": "Intuit Inc. (INTU)",
    "JPM": "JPMorgan Chase & Co. (JPM)",
    "NFLX": "Netflix Inc. (NFLX)",
    "SPGI": "S&P Global Inc. (SPGI)",
    "UNH": "UnitedHealth Group (UNH)",
}

DEFAULT_SCRATCH_DIR = Path(
    r"C:\Users\somab\.gemini\antigravity\brain\100ffbcf-28ec-4a53-8e85-d64450485789\scratch"
)

_BUNDLE_CACHE: Optional[Dict[str, Any]] = None


def _downsample_indices(n_days: int, oos_idx: int = 252, step: int = 7) -> List[int]:
    idx = set(range(0, n_days, step))
    idx.add(0)
    if 0 <= oos_idx < n_days:
        idx.add(oos_idx)
    idx.add(n_days - 1)
    return sorted(idx)


def _equity_and_dd(returns: np.ndarray, initial_cap: float = 100_000.0) -> tuple[np.ndarray, np.ndarray]:
    eq = initial_cap * np.cumprod(1.0 + returns)
    peaks = np.maximum.accumulate(eq)
    dd = (eq - peaks) / peaks * 100.0
    return eq, dd


def _sleeve_equity_and_dd(ret_mat: np.ndarray, initial_cap: float = 100_000.0) -> tuple[np.ndarray, np.ndarray]:
    n, k = ret_mat.shape
    per_s = initial_cap / float(k)
    eq_sl = per_s * np.cumprod(1.0 + ret_mat, axis=0)
    eq = eq_sl.sum(axis=1)
    peaks = np.maximum.accumulate(eq)
    dd = (eq - peaks) / peaks * 100.0
    return eq, dd


def _build_histogram(a: np.ndarray, b: np.ndarray, bins: int = 36, c: Optional[np.ndarray] = None) -> Dict[str, Any]:
    lo = float(min(np.percentile(a, 0.5), np.percentile(b, 0.5)))
    hi = float(max(np.percentile(a, 99.5), np.percentile(b, 99.5)))
    if c is not None:
        lo = float(min(lo, np.percentile(c, 0.5)))
        hi = float(max(hi, np.percentile(c, 99.5)))
    edges = np.linspace(lo, hi, bins + 1)
    ca, _ = np.histogram(a, bins=edges)
    cb, _ = np.histogram(b, bins=edges)
    centers = 0.5 * (edges[:-1] + edges[1:])
    res: Dict[str, Any] = {
        "centers": [round(float(x), 0) for x in centers],
        "wfo_pct": [round(float(cnt / len(a) * 100.0), 2) for cnt in ca],
        "bh_pct": [round(float(cnt / len(b) * 100.0), 2) for cnt in cb],
    }
    if c is not None:
        cc, _ = np.histogram(c, bins=edges)
        res["fixed_pct"] = [round(float(cnt / len(c) * 100.0), 2) for cnt in cc]
    return res


def build_bundle(
    results_json_path: Optional[Path] = None,
    cache_csv_path: Optional[Path] = None,
    out_path: Path = BUNDLE_PATH,
) -> Dict[str, Any]:
    """Builds the compact web bundle from the verified WFO + MC results & daily series."""
    import sys

    scratch = DEFAULT_SCRATCH_DIR
    if str(scratch) not in sys.path:
        sys.path.insert(0, str(scratch))

    import sp500_walkforward_montecarlo as wmc  # noqa: E402

    res_path = results_json_path or (scratch / "sp500_wfo_mc_results.json")
    with open(res_path, "r", encoding="utf-8") as f:
        full_results = json.load(f)

    picked = wmc.select_universe()
    df, _ = wmc.load_data(picked)
    n_days = len(df)
    dates = df.index
    r_cash = (1.0 + wmc.CASH_YIELD_ANNUAL) ** (1.0 / 252.0) - 1.0
    detector = wmc.RegimeDetector(rolling_window_days=20, vol_baseline_window=45)

    stock_results = []
    for sym in picked:
        sr = wmc.run_single_stock_strategies(sym, df[sym].values.astype(float), dates, detector, r_cash)
        stock_results.append(sr)

    bh_mat = np.column_stack([sr["ret_bh"] for sr in stock_results])
    fx_mat = np.column_stack([sr["ret_fixed"] for sr in stock_results])
    wf_mat = np.column_stack([sr["ret_wfo"] for sr in stock_results])
    wf_mask_mat = np.column_stack([sr["wfo_mask"] for sr in stock_results])

    spy_p = df["SPY"].values.astype(float)
    spy_ret = np.zeros(n_days, dtype=float)
    spy_ret[1:] = np.diff(spy_p) / spy_p[:-1]

    # Portfolio daily curves (base $100k)
    bh_sl_eq, bh_sl_dd = _sleeve_equity_and_dd(bh_mat, 100_000.0)
    fx_sl_eq, fx_sl_dd = _sleeve_equity_and_dd(fx_mat, 100_000.0)
    wf_sl_eq, wf_sl_dd = _sleeve_equity_and_dd(wf_mat, 100_000.0)

    ew_bh_eq, ew_bh_dd = _equity_and_dd(bh_mat.mean(axis=1), 100_000.0)
    disp_eq, disp_dd = _equity_and_dd(wf_mat.mean(axis=1), 100_000.0)
    spy_eq, spy_dd = _equity_and_dd(spy_ret, 100_000.0)

    # Pure OOS curves (from index 252 onward, base $100k)
    oos0 = wmc.WARMUP_FOLD_DAYS
    wf_oos_eq, wf_oos_dd = _sleeve_equity_and_dd(wf_mat[oos0:], 100_000.0)
    bh_oos_eq, bh_oos_dd = _sleeve_equity_and_dd(bh_mat[oos0:], 100_000.0)
    spy_oos_eq, spy_oos_dd = _equity_and_dd(spy_ret[oos0:], 100_000.0)

    # Downsampled indices (~185 full pts, ~175 OOS pts)
    full_idx = _downsample_indices(n_days, oos_idx=oos0, step=8)
    oos_rel_idx = _downsample_indices(n_days - oos0, oos_idx=0, step=7)
    date_strs = [d.strftime("%Y-%m-%d") for d in dates]
    full_dates = [date_strs[i] for i in full_idx]
    oos_dates = [date_strs[oos0 + i] for i in oos_rel_idx]

    any_defense = wf_mask_mat.any(axis=1)
    agg_regimes_full = "".join("1" if any_defense[i] else "0" for i in full_idx)
    agg_regimes_oos = "".join("1" if any_defense[oos0 + i] else "0" for i in oos_rel_idx)

    series_full: Dict[str, Any] = {
        "dates": full_dates,
        "regimes": agg_regimes_full,
        "WFO_SLEEVES": {
            "val": [int(round(float(wf_sl_eq[i]))) for i in full_idx],
            "dd": [round(float(wf_sl_dd[i]), 1) for i in full_idx],
        },
        "FIXED_SLEEVES": {
            "val": [int(round(float(fx_sl_eq[i]))) for i in full_idx],
            "dd": [round(float(fx_sl_dd[i]), 1) for i in full_idx],
        },
        "BH_SLEEVES": {
            "val": [int(round(float(bh_sl_eq[i]))) for i in full_idx],
            "dd": [round(float(bh_sl_dd[i]), 1) for i in full_idx],
        },
        "WFO_DISP_BASKET": {
            "val": [int(round(float(disp_eq[i]))) for i in full_idx],
            "dd": [round(float(disp_dd[i]), 1) for i in full_idx],
        },
        "EW_BH_BASKET": {
            "val": [int(round(float(ew_bh_eq[i]))) for i in full_idx],
            "dd": [round(float(ew_bh_dd[i]), 1) for i in full_idx],
        },
        "SPY": {
            "val": [int(round(float(spy_eq[i]))) for i in full_idx],
            "dd": [round(float(spy_dd[i]), 1) for i in full_idx],
        },
        "constituents": {},
    }

    for j, sym in enumerate(picked):
        c_wf_eq, c_wf_dd = _equity_and_dd(wf_mat[:, j], 100_000.0)
        c_bh_eq, c_bh_dd = _equity_and_dd(bh_mat[:, j], 100_000.0)
        c_reg = "".join("1" if wf_mask_mat[i, j] else "0" for i in full_idx)
        series_full["constituents"][sym] = {
            "wfo_val": [int(round(float(c_wf_eq[i]))) for i in full_idx],
            "wfo_dd": [round(float(c_wf_dd[i]), 1) for i in full_idx],
            "bh_val": [int(round(float(c_bh_eq[i]))) for i in full_idx],
            "bh_dd": [round(float(c_bh_dd[i]), 1) for i in full_idx],
            "regimes": c_reg,
        }

    series_oos: Dict[str, Any] = {
        "dates": oos_dates,
        "regimes": agg_regimes_oos,
        "WFO_SLEEVES_OOS": {
            "val": [int(round(float(wf_oos_eq[i]))) for i in oos_rel_idx],
            "dd": [round(float(wf_oos_dd[i]), 1) for i in oos_rel_idx],
        },
        "BH_SLEEVES_OOS": {
            "val": [int(round(float(bh_oos_eq[i]))) for i in oos_rel_idx],
            "dd": [round(float(bh_oos_dd[i]), 1) for i in oos_rel_idx],
        },
        "SPY_OOS": {
            "val": [int(round(float(spy_oos_eq[i]))) for i in oos_rel_idx],
            "dd": [round(float(spy_oos_dd[i]), 1) for i in oos_rel_idx],
        },
    }

    # Reconstruct exact Monte Carlo path arrays for Fan Cone & Histograms
    rng_mc = np.random.default_rng(wmc.SEED)
    n_blocks = (n_days + wmc.BLOCK_LEN - 1) // wmc.BLOCK_LEN
    offsets = np.arange(wmc.BLOCK_LEN)
    starts = rng_mc.integers(0, n_days, size=(wmc.MC_PATHS, n_blocks))
    idx_mc = ((starts[:, :, None] + offsets[None, None, :]) % n_days).reshape(
        wmc.MC_PATHS, n_blocks * wmc.BLOCK_LEN
    )[:, :n_days]

    # Sample trajectories at fan points (step ~28 days -> ~53 points) for lightweight smooth fan cone
    fan_idx = _downsample_indices(n_days, oos_idx=oos0, step=28)
    fan_dates = [date_strs[i] for i in fan_idx]
    wfo_q05 = np.zeros(len(fan_idx))
    wfo_q25 = np.zeros(len(fan_idx))
    wfo_q50 = np.zeros(len(fan_idx))
    wfo_q75 = np.zeros(len(fan_idx))
    wfo_q95 = np.zeros(len(fan_idx))
    bh_q50 = np.zeros(len(fan_idx))

    wfo_end_incomes = np.zeros(wmc.MC_PATHS)
    fx_end_incomes = np.zeros(wmc.MC_PATHS)
    bh_end_incomes = np.zeros(wmc.MC_PATHS)
    bh_mdds_mc = np.zeros(wmc.MC_PATHS)
    wfo_mdds_mc = np.zeros(wmc.MC_PATHS)

    fan_mat_wf = np.zeros((wmc.MC_PATHS, len(fan_idx)), dtype=float)
    fan_mat_bh = np.zeros((wmc.MC_PATHS, len(fan_idx)), dtype=float)

    bs = 1_000
    for s0 in range(0, wmc.MC_PATHS, bs):
        s1 = min(wmc.MC_PATHS, s0 + bs)
        ib = idx_mc[s0:s1]
        per_s = 10_000.0

        eq_wf = (per_s * np.cumprod(1.0 + wf_mat[ib], axis=1)).sum(axis=2)
        eq_fx = (per_s * np.cumprod(1.0 + fx_mat[ib], axis=1)).sum(axis=2)
        eq_bh = (per_s * np.cumprod(1.0 + bh_mat[ib], axis=1)).sum(axis=2)

        wfo_end_incomes[s0:s1] = eq_wf[:, -1] - 100_000.0
        fx_end_incomes[s0:s1] = eq_fx[:, -1] - 100_000.0
        bh_end_incomes[s0:s1] = eq_bh[:, -1] - 100_000.0

        pk_wf = np.maximum.accumulate(eq_wf, axis=1)
        pk_bh = np.maximum.accumulate(eq_bh, axis=1)
        wfo_mdds_mc[s0:s1] = np.min((eq_wf - pk_wf) / pk_wf, axis=1) * 100.0
        bh_mdds_mc[s0:s1] = np.min((eq_bh - pk_bh) / pk_bh, axis=1) * 100.0

        fan_mat_wf[s0:s1] = eq_wf[:, fan_idx]
        fan_mat_bh[s0:s1] = eq_bh[:, fan_idx]

    wfo_q05 = np.percentile(fan_mat_wf, 5, axis=0)
    wfo_q25 = np.percentile(fan_mat_wf, 25, axis=0)
    wfo_q50 = np.percentile(fan_mat_wf, 50, axis=0)
    wfo_q75 = np.percentile(fan_mat_wf, 75, axis=0)
    wfo_q95 = np.percentile(fan_mat_wf, 95, axis=0)
    bh_q50 = np.percentile(fan_mat_bh, 50, axis=0)

    mc_fan = {
        "dates": fan_dates,
        "wfo_p05": [round(float(x), 0) for x in wfo_q05],
        "wfo_p25": [round(float(x), 0) for x in wfo_q25],
        "wfo_p50": [round(float(x), 0) for x in wfo_q50],
        "wfo_p75": [round(float(x), 0) for x in wfo_q75],
        "wfo_p95": [round(float(x), 0) for x in wfo_q95],
        "bh_p50": [round(float(x), 0) for x in bh_q50],
    }

    hist_block = _build_histogram(wfo_end_incomes, bh_end_incomes, bins=34, c=fx_end_incomes)

    # Exact Friction & Threshold Jitter 2,500-path income distribution
    rng_str = np.random.default_rng(wmc.SEED + 2)
    str_incomes = np.zeros(wmc.STRESS_PATHS)
    for m in range(wmc.STRESS_PATHS):
        cost_rate = float(rng_str.uniform(0.0005, 0.0025))
        eps = rng_str.normal(1.0, 0.08, size=4)
        port_mat = np.zeros((n_days, len(stock_results)), dtype=float)
        for j, sr in enumerate(stock_results):
            sig = sr["signals"]
            ret = sig["ret"]
            tb = sig["trend_broken"]
            dd20 = sig["dd20"]
            h_arr = sig["h_vr"]
            sv_arr = sig["svji"]
            mask = np.zeros(n_days, dtype=bool)
            w_arr = np.ones(n_days, dtype=float)
            dl0, dh0, ht0, st0 = 0.08 * eps[0], 0.18 * eps[1], 0.40 * eps[2], 1.25 * eps[3]
            if dh0 <= dl0 + 0.02:
                dh0 = dl0 + 0.03
            m0 = tb[:oos0] & (dd20[:oos0] >= dl0) & (dd20[:oos0] < dh0) & (h_arr[:oos0] < ht0) & (sv_arr[:oos0] >= st0)
            mask[:oos0] = m0
            w_arr[:oos0] = np.where(m0, 0.0, 1.0)
            for fold in sr["fold_records"]:
                cfg = fold["selected_cfg"]
                if cfg is None:
                    continue
                t0, t1 = fold["t0"], fold["t1"]
                dl, dh, ht, st, w = cfg
                dl_j = np.clip(dl * eps[0], 0.02, 0.25)
                dh_j = np.clip(dh * eps[1], dl_j + 0.02, 0.35)
                ht_j = np.clip(ht * eps[2], 0.15, 0.65)
                st_j = np.clip(st * eps[3], 0.90, 2.20)
                mf = tb[t0:t1] & (dd20[t0:t1] >= dl_j) & (dd20[t0:t1] < dh_j) & (h_arr[t0:t1] < ht_j) & (sv_arr[t0:t1] >= st_j)
                mask[t0:t1] = mf
                w_arr[t0:t1] = np.where(mf, w, 1.0)
            r_stock = np.where(mask, w_arr * ret + r_cash, ret)
            sw_events = np.zeros(n_days, dtype=bool)
            sw_events[1:] = mask[1:] != mask[:-1]
            r_stock[sw_events] -= cost_rate
            port_mat[:, j] = r_stock
        eq_s = (10_000.0 * np.cumprod(1.0 + port_mat, axis=0)).sum(axis=1)
        str_incomes[m] = eq_s[-1] - 100_000.0

    bh_base_inc = float(bh_sl_eq[-1] - 100_000.0)
    hist_friction = _build_histogram(str_incomes, np.full(10, bh_base_inc), bins=30)

    # Permutation MDD distribution for Chart B when Permutation mode selected
    rng_perm = np.random.default_rng(wmc.SEED + 1)
    perm_wf_mdd = np.zeros(wmc.MC_PATHS)
    perm_bh_mdd = np.zeros(wmc.MC_PATHS)
    for s0 in range(0, wmc.MC_PATHS, bs):
        s1 = min(wmc.MC_PATHS, s0 + bs)
        ib = np.argsort(rng_perm.random((s1 - s0, n_days)), axis=1)
        eq_wf = (10_000.0 * np.cumprod(1.0 + wf_mat[ib], axis=1)).sum(axis=2)
        eq_bh = (10_000.0 * np.cumprod(1.0 + bh_mat[ib], axis=1)).sum(axis=2)
        pk_wf = np.maximum.accumulate(eq_wf, axis=1)
        pk_bh = np.maximum.accumulate(eq_bh, axis=1)
        perm_wf_mdd[s0:s1] = np.min((eq_wf - pk_wf) / pk_wf, axis=1) * 100.0
        perm_bh_mdd[s0:s1] = np.min((eq_bh - pk_bh) / pk_bh, axis=1) * 100.0

    hist_perm_mdd = _build_histogram(perm_wf_mdd, perm_bh_mdd, bins=30)

    # Generate 21-day block returns (non-overlapping chunks across full horizon) for instant browser live MC
    block_rets = []
    disp_r = wf_mat.mean(axis=1)
    ew_r = bh_mat.mean(axis=1)
    for b0 in range(0, n_days, wmc.BLOCK_LEN):
        b1 = min(n_days, b0 + wmc.BLOCK_LEN)
        rw = float(np.prod(1.0 + disp_r[b0:b1]) - 1.0)
        rb = float(np.prod(1.0 + ew_r[b0:b1]) - 1.0)
        rs = float(np.prod(1.0 + spy_ret[b0:b1]) - 1.0)
        block_rets.append([round(rw, 5), round(rb, 5), round(rs, 5)])

    # Strip heavy fold_records per constituent to keep bundle compact (~40KB total)
    compact_constituents = [
        {
            "ticker": c["ticker"],
            "name": TICKER_NAMES.get(c["ticker"], c["ticker"]),
            "sector": c["sector"],
            "full_10k": c["full_10k"],
            "oos_10k": c["oos_10k"],
            "pass_through_folds": sum(1 for f in c["fold_records"] if f["selected_cfg"] is None),
        }
        for c in full_results["constituents"]
    ]

    bundle = {
        "metadata": full_results["metadata"],
        "data_audit": full_results["data_audit"],
        "portfolio_full_100k": full_results["portfolio_full_100k"],
        "portfolio_oos_100k": full_results["portfolio_oos_100k"],
        "constituents": compact_constituents,
        "walk_forward_folds": full_results["walk_forward_folds"],
        "sector_attribution": full_results["sector_attribution"],
        "monte_carlo_block_bootstrap": full_results["monte_carlo_block_bootstrap"],
        "monte_carlo_iid_permutation": full_results["monte_carlo_iid_permutation"],
        "monte_carlo_friction_jitter": full_results["monte_carlo_friction_jitter"],
        "mc_fan": mc_fan,
        "mc_hist_block": hist_block,
        "mc_hist_perm_mdd": hist_perm_mdd,
        "mc_hist_friction": hist_friction,
        "block_returns_21d": block_rets,
        "series_full": series_full,
        "series_oos": series_oos,
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(bundle, f, separators=(",", ":"))

    return bundle


def load_bundle() -> Dict[str, Any]:
    global _BUNDLE_CACHE
    if _BUNDLE_CACHE is None:
        if not BUNDLE_PATH.exists():
            return build_bundle()
        with open(BUNDLE_PATH, "r", encoding="utf-8") as f:
            _BUNDLE_CACHE = json.load(f)
    return _BUNDLE_CACHE


def _scale_metrics_block(block: Dict[str, Any], scale: float, bench_end: float) -> Dict[str, Any]:
    return {
        "ending_capital": round(block["ending_capital"] * scale, 2),
        "net_profit": round(block["net_income"] * scale, 2),
        "cum_return_pct": block["total_return_pct"],
        "cagr_pct": block["cagr_pct"],
        "max_drawdown_pct": block["max_drawdown_pct"],
        "volatility_pct": block["annualized_vol_pct"],
        "sharpe_ratio": block["sharpe_ratio"],
        "sortino_ratio": block["sortino_ratio"],
        "calmar_ratio": block["calmar_ratio"],
        "win_rate_pct": block["win_rate_pct"],
    }


def get_wfo_mc_strategy_payload(
    trigger_asset: Optional[str] = None,
    initial_capital: float = 100_000.0,
    cash_yield_annual: float = 0.05,
    rf_hurdle_annual: float = 0.02,
    crisis_com_weight: float = -1.0,
    all_datasets: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """
    Returns full strategy_engine.py-compatible payload for `sp500_wfo_mc`,
    scaled dynamically to `initial_capital`.
    """
    b = load_bundle()
    scale = float(initial_capital) / 100_000.0
    req = (trigger_asset or "WFO_SLEEVES").upper()

    is_oos = req == "WFO_SLEEVES_OOS"
    sf = b["series_full"]
    so = b["series_oos"]

    if req in sf["constituents"]:
        c_row = next(x for x in b["constituents"] if x["ticker"] == req)
        s_block = c_row["full_10k"]["wfo"]
        b_block = c_row["full_10k"]["bh"]
        # Individual constituent stored at $10k sleeve base -> scale by 10 to $100k comparison base * scale
        c_scale = 10.0 * scale
        cs_data = sf["constituents"][req]
        dates = sf["dates"]
        s_val = [round(v * scale, 2) for v in cs_data["wfo_val"]]
        b_val = [round(v * scale, 2) for v in cs_data["bh_val"]]
        spy_val = [round(v * scale, 2) for v in sf["SPY"]["val"]]
        s_dd = cs_data["wfo_dd"]
        b_dd = cs_data["bh_dd"]
        regimes = ["STRUCTURAL_SHOCK" if ch == "1" else "TREND_TRACKING" for ch in cs_data["regimes"]]
        strat_m = {
            "ending_capital": round(s_block["ending_capital"] * c_scale, 2),
            "net_profit": round(s_block["net_income"] * c_scale, 2),
            "cum_return_pct": s_block["total_return_pct"],
            "cagr_pct": s_block["cagr_pct"],
            "max_drawdown_pct": s_block["max_drawdown_pct"],
            "volatility_pct": s_block["annualized_vol_pct"],
            "sharpe_ratio": s_block["sharpe_ratio"],
            "sortino_ratio": s_block["sortino_ratio"],
            "calmar_ratio": s_block["calmar_ratio"],
            "win_rate_pct": s_block["win_rate_pct"],
        }
        bench_m = {
            "ending_capital": round(b_block["ending_capital"] * c_scale, 2),
            "net_profit": round(b_block["net_income"] * c_scale, 2),
            "cum_return_pct": b_block["total_return_pct"],
            "cagr_pct": b_block["cagr_pct"],
            "max_drawdown_pct": b_block["max_drawdown_pct"],
            "volatility_pct": b_block["annualized_vol_pct"],
            "sharpe_ratio": b_block["sharpe_ratio"],
            "sortino_ratio": b_block["sortino_ratio"],
            "calmar_ratio": b_block["calmar_ratio"],
            "win_rate_pct": b_block["win_rate_pct"],
        }
        switches_cnt = s_block["regime_switches"]
        def_days = s_block["defense_days"]
        n_eval = 1472
        eq_ticker = req
        eq_name = c_row["name"]
    elif is_oos:
        p_oos = b["portfolio_oos_100k"]
        s_block = p_oos["wfo_sleeves"]
        b_block = p_oos["bh_sleeves"]
        dates = so["dates"]
        s_val = [round(v * scale, 2) for v in so["WFO_SLEEVES_OOS"]["val"]]
        b_val = [round(v * scale, 2) for v in so["BH_SLEEVES_OOS"]["val"]]
        spy_val = [round(v * scale, 2) for v in so["SPY_OOS"]["val"]]
        s_dd = so["WFO_SLEEVES_OOS"]["dd"]
        b_dd = so["BH_SLEEVES_OOS"]["dd"]
        regimes = ["STRUCTURAL_SHOCK" if ch == "1" else "TREND_TRACKING" for ch in so["regimes"]]
        strat_m = _scale_metrics_block(s_block, scale, b_block["ending_capital"] * scale)
        bench_m = _scale_metrics_block(b_block, scale, b_block["ending_capital"] * scale)
        switches_cnt = s_block["regime_switches"]
        def_days = round(s_block["defense_days"] / 10.0)
        n_eval = 1220
        eq_ticker = "10-Stock BH"
        eq_name = "S&P 500 Random-10 Pure OOS Sleeves (2022–2026)"
    else:
        p_full = b["portfolio_full_100k"]
        key_map = {
            "WFO_SLEEVES": ("wfo_sleeves", "bh_sleeves", "WFO_SLEEVES", "BH_SLEEVES"),
            "WFO_DISP_BASKET": ("wfo_disp_rebal", "ew_bh_rebal", "WFO_DISP_BASKET", "EW_BH_BASKET"),
            "FIXED_SLEEVES": ("fixed_sleeves", "bh_sleeves", "FIXED_SLEEVES", "BH_SLEEVES"),
        }
        sk, bk, s_series_key, b_series_key = key_map.get(
            req, ("wfo_sleeves", "bh_sleeves", "WFO_SLEEVES", "BH_SLEEVES")
        )
        s_block = p_full[sk]
        b_block = p_full[bk]
        dates = sf["dates"]
        s_val = [round(v * scale, 2) for v in sf[s_series_key]["val"]]
        b_val = [round(v * scale, 2) for v in sf[b_series_key]["val"]]
        spy_val = [round(v * scale, 2) for v in sf["SPY"]["val"]]
        s_dd = sf[s_series_key]["dd"]
        b_dd = sf[b_series_key]["dd"]
        regimes = ["STRUCTURAL_SHOCK" if ch == "1" else "TREND_TRACKING" for ch in sf["regimes"]]
        strat_m = _scale_metrics_block(s_block, scale, b_block["ending_capital"] * scale)
        bench_m = _scale_metrics_block(b_block, scale, b_block["ending_capital"] * scale)
        switches_cnt = s_block["regime_switches"]
        def_days = round(s_block["defense_days"] / 10.0)
        n_eval = 1472
        eq_ticker = "10-Stock BH"
        eq_name = "S&P 500 Random-10 Universe (ABBV, CRM, DIS, GS, HD, INTU, JPM, NFLX, SPGI, UNH)"

    years = round(n_eval / 252.0, 2)
    alpha_ret = round(strat_m["cum_return_pct"] - bench_m["cum_return_pct"], 2)
    alpha_inc = round(strat_m["net_profit"] - bench_m["net_profit"], 2)
    shock_pct = round(min(100.0, (def_days / max(1, n_eval)) * 100.0), 1)
    peace_pct = round(100.0 - shock_pct, 1)

    mc_blk = b["monte_carlo_block_bootstrap"]["wfo_sleeves"]
    advice = {
        "executive_verdict": (
            f"Walk-Forward I-Engine on {eq_name} generated ${strat_m['net_profit']:,.2f} net income "
            f"({strat_m['cum_return_pct']:+.2f}%) vs. ${bench_m['net_profit']:,.2f} for Buy & Hold "
            f"({alpha_inc:+,.2f} net dollar alpha, {strat_m['sharpe_ratio']:.2f} vs. {bench_m['sharpe_ratio']:.2f} Sharpe). "
            f"Across 10,000 Circular Block-Bootstrap Monte Carlo paths, WFO beat Buy & Hold in "
            f"{mc_blk['vs_benchmark']['prob_outperform_income_pct']:.2f}% of simulations with shallower drawdown in "
            f"{mc_blk['vs_benchmark']['prob_lower_mdd_pct']:.2f}% of paths."
        ),
        "outperformed": bool(strat_m["cum_return_pct"] > bench_m["cum_return_pct"]),
        "alpha_cum_pct": alpha_ret,
        "pillars": [
            {
                "title": "Pillar 1: Zero-Lookahead Walk-Forward Adaptation",
                "badge": "10 Chronological Folds",
                "accent": "emerald",
                "details": (
                    "Every 126 trading days (6 months) from 2022–2026, each constituent calibrates Variance-Ratio Hurst \\(H < H_{\\max}\\) "
                    "and Semivariance Jump \\(J \\ge J_{\\max}\\) thresholds strictly on its trailing 378-day window before trading out-of-sample."
                ),
            },
            {
                "title": "Pillar 2: Safety-Gate Pass-Through Discipline",
                "badge": "20% Pass-Through Gate",
                "accent": "indigo",
                "details": (
                    "Whenever in-sample hedging fails to beat Buy & Hold cleanly, WFO defaults to 100% long Equity Pass-Through (20/100 stock-folds). "
                    "This prevents whipsaw drag on persistent momentum leaders like ABBV and NFLX, cutting switches from 564 to 296."
                ),
            },
            {
                "title": "Pillar 3: SPY Relative Outperformance",
                "badge": "Beats SPY OOS",
                "accent": "emerald",
                "details": (
                    "Although this random 10-stock sample lagged SPY by -30.29 pp under passive Buy & Hold in 2022–2026 (+40.15% vs +70.44%), "
                    "applying the WFO I-Engine overlay raised OOS net income by +79.7% ($72,150 vs $40,148 on $100k), surpassing SPY ($70,441)."
                ),
            },
            {
                "title": "Pillar 4: 10,000-Path Monte Carlo & Slippage Resilience",
                "badge": "99.5% Stress Survival",
                "accent": "amber",
                "details": (
                    "Under 5–25 bps one-way slippage and ±8% parameter threshold jitter across 2,500 stress paths, WFO still beat frictionless "
                    "Buy & Hold in 99.52% of paths (mean alpha +$23,229 on $100k)."
                ),
            },
        ],
        "actionable_recommendations": [
            {
                "step": "1. Rolling 378d WFO Refit",
                "action": "Re-optimize Hurst/Semivariance thresholds every 126 trading days per sleeve using strictly lagged \\(t-1\\) closes.",
            },
            {
                "step": "2. Enforce Pass-Through Gate",
                "action": "Require an in-sample risk-adjusted hurdle beat before activating tactical shorting; otherwise stay 100% long.",
            },
            {
                "step": "3. Monitor Gap-Down Risk",
                "action": "Single-stock earnings gaps (e.g. NFLX/INTU) can bypass 7d variance windows; cap post-gap short entries or use basket dispersion.",
            },
            {
                "step": "4. Harvest T-Bill Cash Yield",
                "action": "Sweep cash reserves into short-duration Treasury Bills during defensive triggers so cash earns 5% p.a. compounding carry.",
            },
        ],
    }

    return {
        "dataset": {
            "id": "sp500_wfo_mc",
            "name": "S&P 500 Random-10 Walk-Forward & Monte Carlo (2021–2026 · 10 OOS Folds + 10k MC)",
            "equity_ticker": eq_ticker,
            "commodity_ticker": "SPY",
            "equity_name": eq_name,
            "commodity_name": "SPDR S&P 500 ETF Trust (SPY)",
            "epoch_description": (
                "10 randomly sampled non-Top-8 S&P 500 stocks (seed=2026: ABBV, CRM, DIS, GS, HD, INTU, JPM, NFLX, SPGI, UNH) "
                "tested via 10 chronological Walk-Forward OOS folds (2022–2026) and 10,000-path Monte Carlo simulation vs. Buy & Hold and SPY."
            ),
        },
        "trigger_asset": req,
        "constituent_leaderboard": None,
        "sub_windows": None,
        "horizon": {
            "start": dates[0],
            "end": dates[-1],
            "years": years,
            "total_trading_days": n_eval,
        },
        "parameters": {
            "initial_capital": initial_capital,
            "cash_yield_annual_pct": round(cash_yield_annual * 100.0, 1),
            "rf_hurdle_annual_pct": round(rf_hurdle_annual * 100.0, 1),
            "crisis_com_weight": crisis_com_weight,
            "warmup_days": 252,
        },
        "metrics": {
            "strategy": strat_m,
            "benchmark": bench_m,
            "alpha": {
                "delta_cum_return_pct": alpha_ret,
                "delta_cagr_pct": round(strat_m["cagr_pct"] - bench_m["cagr_pct"], 2),
                "delta_mdd_pct": round(strat_m["max_drawdown_pct"] - bench_m["max_drawdown_pct"], 2),
                "delta_sharpe": round(strat_m["sharpe_ratio"] - bench_m["sharpe_ratio"], 2),
                "capital_multiple": round(strat_m["ending_capital"] / max(1.0, bench_m["ending_capital"]), 2),
                "outperformed": bool(strat_m["cum_return_pct"] > bench_m["cum_return_pct"]),
            },
            "regime_stats": {
                "peace_days": max(0, n_eval - def_days),
                "shock_days": def_days,
                "peace_pct": peace_pct,
                "shock_pct": shock_pct,
                "total_switches": switches_cnt,
                "annual_switches": round(switches_cnt / max(0.5, years), 1),
            },
        },
        "chart_series": {
            "dates": dates,
            "strategy_val": s_val,
            "benchmark_val": b_val,
            "spy_val": spy_val,
            "strategy_dd": s_dd,
            "benchmark_dd": b_dd,
            "regimes": regimes,
        },
        "wfo_mc": {
            "scale": scale,
            "initial_capital": initial_capital,
            "oos_start_date": "2022-01-03",
            "is_constituent": req in sf["constituents"],
            "selected_mode": req,
            "data_audit": b["data_audit"],
            "portfolio_full_100k": b["portfolio_full_100k"],
            "portfolio_oos_100k": b["portfolio_oos_100k"],
            "constituents": b["constituents"],
            "walk_forward_folds": b["walk_forward_folds"],
            "sector_attribution": b["sector_attribution"],
            "monte_carlo_block_bootstrap": b["monte_carlo_block_bootstrap"],
            "monte_carlo_iid_permutation": b["monte_carlo_iid_permutation"],
            "monte_carlo_friction_jitter": b["monte_carlo_friction_jitter"],
            "mc_fan": b["mc_fan"],
            "mc_hist_block": b["mc_hist_block"],
            "mc_hist_perm_mdd": b["mc_hist_perm_mdd"],
            "mc_hist_friction": b["mc_hist_friction"],
            "block_returns_21d": b["block_returns_21d"],
        },
        "switch_events_sample": [],
        "strategic_advice": advice,
        "all_datasets": all_datasets or [],
    }


if __name__ == "__main__":
    bundle = build_bundle()
    size_kb = BUNDLE_PATH.stat().st_size / 1024.0
    print(f"Generated {BUNDLE_PATH} ({size_kb:.1f} KB)")
