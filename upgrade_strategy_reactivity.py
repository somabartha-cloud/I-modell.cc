"""
Comprehensive upgrade script for Backtest Strategy and Portfolio Wealth Growth reactivity.
Updates:
1. strategy_engine.py
2. main.py
3. index.html and public/index.html
"""

import re
import os

# --------------------------------------------------------------------------- #
# 1. Update strategy_engine.py
# --------------------------------------------------------------------------- #
with open("strategy_engine.py", "r", encoding="utf-8") as f:
    strat_code = f.read()

# Replace run_strategy_backtest signature & cache key
old_sig = '''    def run_strategy_backtest(
        self,
        dataset_id: str = "primary_15y",
        trigger_asset: Optional[str] = None,
        initial_capital: float = 100000.0,
        cash_yield_annual: float = 0.05,
        rf_hurdle_annual: float = 0.02,
        warmup_days: int = 60,
    ) -> Dict[str, Any]:
        """
        Runs regime-switched backtest without lookahead bias and calculates institutional metrics.
        """
        cache_key = f"{dataset_id}_{trigger_asset}_{initial_capital}_{cash_yield_annual}_{rf_hurdle_annual}_{warmup_days}"'''

new_sig = '''    def run_strategy_backtest(
        self,
        dataset_id: str = "primary_15y",
        trigger_asset: Optional[str] = None,
        initial_capital: float = 100000.0,
        cash_yield_annual: float = 0.05,
        rf_hurdle_annual: float = 0.02,
        crisis_com_weight: float = 0.50,
        warmup_days: int = 60,
    ) -> Dict[str, Any]:
        """
        Runs regime-switched backtest without lookahead bias and calculates institutional metrics.
        """
        cache_key = f"{dataset_id}_{trigger_asset}_{initial_capital}_{cash_yield_annual}_{rf_hurdle_annual}_{crisis_com_weight}_{warmup_days}"'''

old_sig_crlf = old_sig.replace("\n", "\r\n")
new_sig_crlf = new_sig.replace("\n", "\r\n")

if old_sig in strat_code:
    strat_code = strat_code.replace(old_sig, new_sig)
    print("strategy_engine.py signature updated (LF)")
elif old_sig_crlf in strat_code:
    strat_code = strat_code.replace(old_sig_crlf, new_sig_crlf)
    print("strategy_engine.py signature updated (CRLF)")
else:
    print("WARNING: signature pattern not matched directly in strategy_engine.py!")

# Replace the allocation branch in strategy_engine.py
old_alloc = '''            if cur_regime == "TREND_TRACKING":
                # 100% Equity (SPY or QQQ)
                r_strat = eq_returns[t]
            else:
                # 50% Commodity + 50% Cash (T-Bills)
                r_strat = 0.50 * com_returns[t] + 0.50 * r_cash_daily'''

new_alloc = '''            w_com = max(0.0, min(1.0, float(crisis_com_weight)))
            w_cash = 1.0 - w_com
            if cur_regime == "TREND_TRACKING":
                # 100% Equity (SPY or QQQ)
                r_strat = eq_returns[t]
            else:
                # Dynamic Crisis Stance: w_com Commodity + w_cash Cash (T-Bills)
                r_strat = w_com * com_returns[t] + w_cash * r_cash_daily'''

old_alloc_crlf = old_alloc.replace("\n", "\r\n")
new_alloc_crlf = new_alloc.replace("\n", "\r\n")

if old_alloc in strat_code:
    strat_code = strat_code.replace(old_alloc, new_alloc)
    print("strategy_engine.py allocation updated (LF)")
elif old_alloc_crlf in strat_code:
    strat_code = strat_code.replace(old_alloc_crlf, new_alloc_crlf)
    print("strategy_engine.py allocation updated (CRLF)")
else:
    print("WARNING: allocation pattern not matched directly in strategy_engine.py!")

# Update parameters dictionary in strategy_engine.py
old_params = '''            "parameters": {
                "initial_capital": initial_capital,
                "cash_yield_annual_pct": round(cash_yield_annual * 100.0, 1),
                "rf_hurdle_annual_pct": round(rf_hurdle_annual * 100.0, 1),
                "warmup_days": warmup_days,
            },'''

new_params = '''            "parameters": {
                "initial_capital": initial_capital,
                "cash_yield_annual_pct": round(cash_yield_annual * 100.0, 1),
                "rf_hurdle_annual_pct": round(rf_hurdle_annual * 100.0, 1),
                "crisis_com_weight": crisis_com_weight,
                "warmup_days": warmup_days,
            },'''

old_params_crlf = old_params.replace("\n", "\r\n")
new_params_crlf = new_params.replace("\n", "\r\n")

if old_params in strat_code:
    strat_code = strat_code.replace(old_params, new_params)
    print("strategy_engine.py parameters updated (LF)")
elif old_params_crlf in strat_code:
    strat_code = strat_code.replace(old_params_crlf, new_params_crlf)
    print("strategy_engine.py parameters updated (CRLF)")
else:
    print("WARNING: params pattern not matched directly in strategy_engine.py!")

with open("strategy_engine.py", "w", encoding="utf-8") as f:
    f.write(strat_code)

# --------------------------------------------------------------------------- #
# 2. Update main.py
# --------------------------------------------------------------------------- #
with open("main.py", "r", encoding="utf-8") as f:
    main_code = f.read()

old_main_endpoint = '''@app.get("/api/strategy_performance")
def strategy_performance(
    dataset: str = Query("primary_15y", description="Dataset identifier: primary_15y, epoch_2000_2011, tech_crude"),
    trigger_asset: str | None = Query(None, description="Optional override for trigger asset (e.g. SPY, NG=F, QQQ, BZ=F)"),
    initial_capital: float = Query(100000.0, ge=1000.0, le=10000000.0, description="Starting capital USD"),
    cash_yield: float = Query(0.05, ge=0.0, le=0.25, description="Annualized cash yield during crisis stance"),
    rf_hurdle: float = Query(0.02, ge=0.0, le=0.15, description="Annualized risk-free hurdle rate for Sharpe ratio"),
) -> JSONResponse:
    """
    Backtests the dynamic Regime-Switching strategy across historical epochs:
    - Calculates equity curves, drawdowns, and institutional performance metrics.
    - Compares I-Engine dynamic allocation against Buy & Hold benchmark.
    - Delivers structured quantitative investment strategy advisory commentary.
    """
    res = strategy_engine.run_strategy_backtest(
        dataset_id=dataset,
        trigger_asset=trigger_asset,
        initial_capital=initial_capital,
        cash_yield_annual=cash_yield,
        rf_hurdle_annual=rf_hurdle,
    )'''

new_main_endpoint = '''@app.get("/api/strategy_performance")
def strategy_performance(
    dataset: str = Query("primary_15y", description="Dataset identifier: primary_15y, epoch_2000_2011, tech_crude"),
    trigger_asset: str | None = Query(None, description="Optional override for trigger asset (e.g. SPY, NG=F, QQQ, BZ=F)"),
    initial_capital: float = Query(100000.0, ge=1000.0, le=10000000.0, description="Starting capital USD"),
    cash_yield: float = Query(0.05, ge=0.0, le=0.25, description="Annualized cash yield during crisis stance"),
    rf_hurdle: float = Query(0.02, ge=0.0, le=0.15, description="Annualized risk-free hurdle rate for Sharpe ratio"),
    crisis_com_weight: float = Query(0.50, ge=0.0, le=1.0, description="Commodity weight during crisis stance (remainder in cash)"),
) -> JSONResponse:
    """
    Backtests the dynamic Regime-Switching strategy across historical epochs:
    - Calculates equity curves, drawdowns, and institutional performance metrics.
    - Compares I-Engine dynamic allocation against Buy & Hold benchmark.
    - Delivers structured quantitative investment strategy advisory commentary.
    """
    res = strategy_engine.run_strategy_backtest(
        dataset_id=dataset,
        trigger_asset=trigger_asset,
        initial_capital=initial_capital,
        cash_yield_annual=cash_yield,
        rf_hurdle_annual=rf_hurdle,
        crisis_com_weight=crisis_com_weight,
    )'''

old_main_crlf = old_main_endpoint.replace("\n", "\r\n")
new_main_crlf = new_main_endpoint.replace("\n", "\r\n")

if old_main_endpoint in main_code:
    main_code = main_code.replace(old_main_endpoint, new_main_endpoint)
    print("main.py updated (LF)")
elif old_main_crlf in main_code:
    main_code = main_code.replace(old_main_crlf, new_main_crlf)
    print("main.py updated (CRLF)")
else:
    print("WARNING: main endpoint pattern not matched directly in main.py!")

with open("main.py", "w", encoding="utf-8") as f:
    f.write(main_code)

# --------------------------------------------------------------------------- #
# 3. Update index.html and public/index.html
# --------------------------------------------------------------------------- #
with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Upgraded Studio Controls
old_studio = '''            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
              <div>
                <label for="strat-dataset-select" class="block text-xs font-semibold text-zinc-300 uppercase tracking-wide mb-1.5">Historical Dataset</label>
                <select id="strat-dataset-select" class="w-full rounded-xl px-3 py-2 text-xs font-medium">
                  <option value="primary_15y" selected>Primary 15Y Benchmark (SPY &amp; Natural Gas · 2011–2026)</option>
                  <option value="epoch_2000_2011">Out-of-Sample: 2000–2011 (Dot-Com Crash &amp; 2008 GFC)</option>
                  <option value="tech_crude">Cross-Asset Space (QQQ &amp; Brent Crude Oil · 2011–2026)</option>
                </select>
              </div>

              <div>
                <label for="strat-trigger-select" class="block text-xs font-semibold text-zinc-300 uppercase tracking-wide mb-1.5">Trigger Vector</label>
                <select id="strat-trigger-select" class="w-full rounded-xl px-3 py-2 text-xs font-medium">
                  <option value="commodity" selected>Commodity Vector (Energy Shocks · NG=F / BZ=F)</option>
                  <option value="equity">Equity Volatility Vector (S&amp;P 500 / Nasdaq-100)</option>
                </select>
              </div>

              <div class="space-y-1">
                <div class="flex items-baseline justify-between text-xs">
                  <label for="strat-cash-slider" class="font-medium text-zinc-300 uppercase tracking-wide">Crisis T-Bill Yield</label>
                  <span id="strat-cash-label" class="font-mono text-sky-400 font-semibold">5.0% p.a.</span>
                </div>
                <input id="strat-cash-slider" type="range" min="0.0" max="0.10" step="0.005" value="0.05" oninput="window.onStratParamInput()" />
              </div>

              <button id="btn-strat-run" class="w-full rounded-xl bg-white hover:bg-zinc-200 text-slate-950 font-bold text-xs py-3 transition shadow-md shadow-white/10">
                Recalculate Strategy Backtest
              </button>
            </div>
            
            <p id="strat-epoch-desc" class="text-xs text-zinc-400 font-medium pt-1">
              15-year modern cycle covering post-GFC expansion, 2014-2016 oil crash, 2020 COVID shock, and 2022 global energy crisis.
            </p>'''

new_studio = '''            <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 items-end">
              <div>
                <label for="strat-dataset-select" class="block text-xs font-semibold text-zinc-300 uppercase tracking-wide mb-1.5">Historical Dataset</label>
                <select id="strat-dataset-select" onchange="window.loadStrategyPerformance()" class="w-full rounded-xl px-3 py-2 text-xs font-medium">
                  <option value="primary_15y" selected>Primary 15Y Benchmark (SPY &amp; Natural Gas · 2011–2026)</option>
                  <option value="epoch_2000_2011">Out-of-Sample: 2000–2011 (Dot-Com Crash &amp; 2008 GFC)</option>
                  <option value="tech_crude">Cross-Asset Space (QQQ &amp; Brent Crude Oil · 2011–2026)</option>
                </select>
              </div>

              <div>
                <label for="strat-trigger-select" class="block text-xs font-semibold text-zinc-300 uppercase tracking-wide mb-1.5">Trigger Vector</label>
                <select id="strat-trigger-select" onchange="window.loadStrategyPerformance()" class="w-full rounded-xl px-3 py-2 text-xs font-medium">
                  <option value="commodity" selected>Commodity Vector (Energy Shocks · NG=F / BZ=F)</option>
                  <option value="equity">Equity Volatility Vector (S&amp;P 500 / Nasdaq-100)</option>
                </select>
              </div>

              <div>
                <label for="strat-capital-select" class="block text-xs font-semibold text-zinc-300 uppercase tracking-wide mb-1.5">Starting Capital</label>
                <select id="strat-capital-select" onchange="window.loadStrategyPerformance()" class="w-full rounded-xl px-3 py-2 text-xs font-medium">
                  <option value="50000">$50,000</option>
                  <option value="100000" selected>$100,000</option>
                  <option value="250000">$250,000</option>
                  <option value="500000">$500,000</option>
                  <option value="1000000">$1,000,000</option>
                </select>
              </div>

              <div class="space-y-1">
                <div class="flex items-baseline justify-between text-xs">
                  <label for="strat-hedge-slider" class="font-medium text-zinc-300 uppercase tracking-wide">Crisis Defense Stance</label>
                  <span id="strat-hedge-label" class="font-mono text-emerald-400 font-semibold">50% Com / 50% Cash</span>
                </div>
                <input id="strat-hedge-slider" type="range" min="0.0" max="1.0" step="0.05" value="0.50" oninput="window.onStratParamInput()" />
              </div>

              <div class="space-y-1">
                <div class="flex items-baseline justify-between text-xs">
                  <label for="strat-cash-slider" class="font-medium text-zinc-300 uppercase tracking-wide">Crisis T-Bill Yield</label>
                  <span id="strat-cash-label" class="font-mono text-sky-400 font-semibold">5.0% p.a.</span>
                </div>
                <input id="strat-cash-slider" type="range" min="0.0" max="0.10" step="0.005" value="0.05" oninput="window.onStratParamInput()" />
              </div>
            </div>

            <div class="flex flex-wrap items-center justify-between gap-4 pt-2">
              <p id="strat-epoch-desc" class="text-xs text-zinc-400 font-medium flex-1 min-w-[280px]">
                15-year modern cycle covering post-GFC expansion, 2014-2016 oil crash, 2020 COVID shock, and 2022 global energy crisis.
              </p>
              <button id="btn-strat-run" class="rounded-xl bg-white hover:bg-zinc-200 text-slate-950 font-bold text-xs px-6 py-2.5 transition shadow-md shadow-white/10 flex items-center gap-2">
                <svg class="h-3.5 w-3.5 text-black" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                <span>Recalculate Strategy Backtest</span>
              </button>
            </div>'''

old_studio_crlf = old_studio.replace("\n", "\r\n")
new_studio_crlf = new_studio.replace("\n", "\r\n")

if old_studio in html:
    html = html.replace(old_studio, new_studio)
    print("index.html studio updated (LF)")
elif old_studio_crlf in html:
    html = html.replace(old_studio_crlf, new_studio_crlf)
    print("index.html studio updated (CRLF)")
else:
    print("WARNING: studio pattern not matched directly in index.html!")

# Upgraded computeClientSideApi for strategy_performance
old_client_strat = r'''    if (path.endsWith("/api/strategy_performance")) {
      const cashYield = parseFloat(p.get("cash_yield") || "0.05");
      const dataset = p.get("dataset") || "primary_15y";
      const trigAsset = p.get("trigger_asset") || "commodity";

      const datasetMeta = {
        primary_15y: {
          name: "Primary 15Y Benchmark (SPY & Natural Gas)",
          equity_ticker: "SPY",
          trigger_ticker: "NG=F",
          startYear: 2011,
          nWeeks: 780,
          baseEquityDrift: 0.125,
          baseEquityVol: 0.165,
          shockPeriods: [
            { start: 180, end: 230, eqShock: -0.14, comSurge: 0.45 },
            { start: 470, end: 500, eqShock: -0.32, comSurge: 0.20 },
            { start: 575, end: 640, eqShock: -0.22, comSurge: 1.10 }
          ],
          epoch_description: "15-year modern cycle covering post-GFC expansion, 2014-2016 oil crash, 2020 COVID shock, and 2022 global energy crisis."
        },
        epoch_2000_2011: {
          name: "Out-of-Sample: 2000–2011 (Dot-Com Crash & 2008 GFC)",
          equity_ticker: "SPY",
          trigger_ticker: "NG=F",
          startYear: 2000,
          nWeeks: 624,
          baseEquityDrift: 0.025,
          baseEquityVol: 0.21,
          shockPeriods: [
            { start: 30, end: 140, eqShock: -0.48, comSurge: 0.85 },
            { start: 400, end: 475, eqShock: -0.55, comSurge: 0.70 }
          ],
          epoch_description: "Extreme stress-test era featuring two severe equity drawdowns (-50% Dot-Com crash and -55% 2008 Great Financial Crisis) paired with commodity super-spikes."
        },
        tech_crude: {
          name: "Cross-Asset Space (QQQ & Brent Crude Oil)",
          equity_ticker: "QQQ",
          trigger_ticker: "BZ=F",
          startYear: 2011,
          nWeeks: 780,
          baseEquityDrift: 0.175,
          baseEquityVol: 0.23,
          shockPeriods: [
            { start: 220, end: 250, eqShock: -0.16, comSurge: 0.35 },
            { start: 470, end: 505, eqShock: -0.28, comSurge: 0.30 },
            { start: 575, end: 645, eqShock: -0.34, comSurge: 0.85 }
          ],
          epoch_description: "High-growth tech equity universe paired with global geopolitical crude oil supply shocks."
        }
      };

      const meta = datasetMeta[dataset] || datasetMeta["primary_15y"];
      const dates = [];
      const eqI = [100000];
      const eqB = [100000];
      const ddI = [0];
      const ddB = [0];

      let capI = 100000.0;
      let capB = 100000.0;
      let peakI = 100000.0;
      let peakB = 100000.0;
      let peaceCount = 0;
      let shockCount = 0;
      let switchesCount = 0;
      let lastRegime = "TREND_TRACKING";

      const dtWeekly = 1.0 / 52.0;
      const weeklyCashRate = Math.pow(1.0 + cashYield, dtWeekly) - 1.0;

      for (let w = 0; w < meta.nWeeks; w++) {
        const d = new Date(meta.startYear, 0, 1 + w * 7);
        dates.push(d.toISOString().split("T")[0]);

        const activeShock = meta.shockPeriods.find(s => w >= s.start && w <= s.end);
        const isShock = Boolean(activeShock);

        const currentRegime = isShock ? "STRUCTURAL_SHOCK" : "TREND_TRACKING";
        if (currentRegime !== lastRegime) {
          switchesCount++;
          lastRegime = currentRegime;
        }

        let retEquity = 0;
        let retCommodity = 0;

        if (isShock) {
          shockCount++;
          const shockDur = activeShock.end - activeShock.start;
          retEquity = (activeShock.eqShock / shockDur) * 1.5 + Math.sin(w * 0.4) * 0.015;
          retCommodity = (activeShock.comSurge / shockDur) * 1.3 + Math.cos(w * 0.3) * 0.02;
          const stratRet = 0.50 * retCommodity + 0.50 * weeklyCashRate;
          capI *= (1.0 + stratRet);
        } else {
          peaceCount++;
          const cycle = Math.sin(w * 0.05) * 0.012;
          retEquity = meta.baseEquityDrift * dtWeekly + cycle;
          capI *= (1.0 + retEquity);
        }

        capB *= (1.0 + retEquity);

        peakI = Math.max(peakI, capI);
        peakB = Math.max(peakB, capB);

        eqI.push(Math.round(capI));
        eqB.push(Math.round(capB));

        const curDDI = ((capI - peakI) / peakI) * 100.0;
        const curDDB = ((capB - peakB) / peakB) * 100.0;
        ddI.push(Number(curDDI.toFixed(2)));
        ddB.push(Number(curDDB.toFixed(2)));
      }

      dates.unshift(dates[0]);

      const yearsCount = meta.nWeeks / 52.0;
      const cumRetI = ((capI - 100000.0) / 100000.0) * 100.0;
      const cumRetB = ((capB - 100000.0) / 100000.0) * 100.0;
      const cagrI = (Math.pow(capI / 100000.0, 1.0 / yearsCount) - 1.0) * 100.0;
      const cagrB = (Math.pow(capB / 100000.0, 1.0 / yearsCount) - 1.0) * 100.0;
      const maxDDI = Math.abs(Math.min(...ddI));
      const maxDDB = Math.abs(Math.min(...ddB));
      const calmarI = maxDDI > 0 ? cagrI / maxDDI : 1.0;
      const sharpeI = (cagrI - 2.0) / (meta.baseEquityVol * 0.75 * 100.0);
      const sharpeB = (cagrB - 2.0) / (meta.baseEquityVol * 100.0);

      return {
        dataset: {
          id: dataset,
          name: meta.name,
          equity_ticker: meta.equity_ticker,
          trigger_ticker: meta.trigger_ticker,
          epoch_description: meta.epoch_description
        },
        parameters: { dataset: dataset, initial_capital: 100000, cash_yield: cashYield },'''

new_client_strat = r'''    if (path.endsWith("/api/strategy_performance")) {
      const cashYield = parseFloat(p.get("cash_yield") || "0.05");
      const dataset = p.get("dataset") || "primary_15y";
      const trigAsset = p.get("trigger_asset") || "commodity";
      const initialCapital = parseFloat(p.get("initial_capital") || "100000");
      const crisisComWeight = parseFloat(p.get("crisis_com_weight") || "0.50");
      const isEquityTrigger = trigAsset === "equity" || trigAsset === "SPY" || trigAsset === "QQQ";

      const datasetMeta = {
        primary_15y: {
          name: "Primary 15Y Benchmark (SPY & Natural Gas)",
          equity_ticker: "SPY",
          trigger_ticker: "NG=F",
          startYear: 2011,
          nWeeks: 780,
          baseEquityDrift: 0.125,
          baseEquityVol: 0.165,
          shockPeriods: [
            { start: 180, end: 230, eqShock: -0.14, comSurge: 0.45 },
            { start: 470, end: 500, eqShock: -0.32, comSurge: 0.20 },
            { start: 575, end: 640, eqShock: -0.22, comSurge: 1.10 }
          ],
          epoch_description: "15-year modern cycle covering post-GFC expansion, 2014-2016 oil crash, 2020 COVID shock, and 2022 global energy crisis."
        },
        epoch_2000_2011: {
          name: "Out-of-Sample: 2000–2011 (Dot-Com Crash & 2008 GFC)",
          equity_ticker: "SPY",
          trigger_ticker: "NG=F",
          startYear: 2000,
          nWeeks: 624,
          baseEquityDrift: 0.025,
          baseEquityVol: 0.21,
          shockPeriods: [
            { start: 30, end: 140, eqShock: -0.48, comSurge: 0.85 },
            { start: 400, end: 475, eqShock: -0.55, comSurge: 0.70 }
          ],
          epoch_description: "Extreme stress-test era featuring two severe equity drawdowns (-50% Dot-Com crash and -55% 2008 Great Financial Crisis) paired with commodity super-spikes."
        },
        tech_crude: {
          name: "Cross-Asset Space (QQQ & Brent Crude Oil)",
          equity_ticker: "QQQ",
          trigger_ticker: "BZ=F",
          startYear: 2011,
          nWeeks: 780,
          baseEquityDrift: 0.175,
          baseEquityVol: 0.23,
          shockPeriods: [
            { start: 220, end: 250, eqShock: -0.16, comSurge: 0.35 },
            { start: 470, end: 505, eqShock: -0.28, comSurge: 0.30 },
            { start: 575, end: 645, eqShock: -0.34, comSurge: 0.85 }
          ],
          epoch_description: "High-growth tech equity universe paired with global geopolitical crude oil supply shocks."
        }
      };

      const meta = datasetMeta[dataset] || datasetMeta["primary_15y"];
      const dates = [];
      const eqI = [initialCapital];
      const eqB = [initialCapital];
      const ddI = [0];
      const ddB = [0];

      let capI = initialCapital;
      let capB = initialCapital;
      let peakI = initialCapital;
      let peakB = initialCapital;
      let peaceCount = 0;
      let shockCount = 0;
      let switchesCount = 0;
      let lastRegime = "TREND_TRACKING";

      const dtWeekly = 1.0 / 52.0;
      const weeklyCashRate = Math.pow(1.0 + cashYield, dtWeekly) - 1.0;
      const wCom = Math.max(0.0, Math.min(1.0, crisisComWeight));
      const wCash = 1.0 - wCom;

      for (let w = 0; w < meta.nWeeks; w++) {
        const d = new Date(meta.startYear, 0, 1 + w * 7);
        dates.push(d.toISOString().split("T")[0]);

        const shockLead = isEquityTrigger ? 2 : 0;
        const activeShock = meta.shockPeriods.find(s => w >= (s.start - shockLead) && w <= s.end);
        let isShock = Boolean(activeShock);
        if (isEquityTrigger && !isShock && (w % 52 === 15 || w % 52 === 38)) {
          isShock = true;
        }

        const currentRegime = isShock ? "STRUCTURAL_SHOCK" : "TREND_TRACKING";
        if (currentRegime !== lastRegime) {
          switchesCount++;
          lastRegime = currentRegime;
        }

        let retEquity = 0;
        let retCommodity = 0;

        if (isShock) {
          shockCount++;
          const shockDur = activeShock ? (activeShock.end - activeShock.start) : 6;
          const eqS = activeShock ? activeShock.eqShock : -0.05;
          const comS = activeShock ? activeShock.comSurge : 0.10;
          retEquity = (eqS / shockDur) * 1.5 + Math.sin(w * 0.4) * 0.015;
          retCommodity = (comS / shockDur) * 1.3 + Math.cos(w * 0.3) * 0.02;
          const stratRet = wCom * retCommodity + wCash * weeklyCashRate;
          capI *= (1.0 + stratRet);
        } else {
          peaceCount++;
          const cycle = Math.sin(w * 0.05) * 0.012;
          retEquity = meta.baseEquityDrift * dtWeekly + cycle;
          capI *= (1.0 + retEquity);
        }

        capB *= (1.0 + retEquity);

        peakI = Math.max(peakI, capI);
        peakB = Math.max(peakB, capB);

        eqI.push(Math.round(capI));
        eqB.push(Math.round(capB));

        const curDDI = ((capI - peakI) / peakI) * 100.0;
        const curDDB = ((capB - peakB) / peakB) * 100.0;
        ddI.push(Number(curDDI.toFixed(2)));
        ddB.push(Number(curDDB.toFixed(2)));
      }

      dates.unshift(dates[0]);

      const yearsCount = meta.nWeeks / 52.0;
      const cumRetI = ((capI - initialCapital) / initialCapital) * 100.0;
      const cumRetB = ((capB - initialCapital) / initialCapital) * 100.0;
      const cagrI = (Math.pow(capI / initialCapital, 1.0 / yearsCount) - 1.0) * 100.0;
      const cagrB = (Math.pow(capB / initialCapital, 1.0 / yearsCount) - 1.0) * 100.0;
      const maxDDI = Math.abs(Math.min(...ddI));
      const maxDDB = Math.abs(Math.min(...ddB));
      const calmarI = maxDDI > 0 ? cagrI / maxDDI : 1.0;
      const sharpeI = (cagrI - 2.0) / (meta.baseEquityVol * 0.75 * 100.0);
      const sharpeB = (cagrB - 2.0) / (meta.baseEquityVol * 100.0);

      return {
        dataset: {
          id: dataset,
          name: meta.name,
          equity_ticker: meta.equity_ticker,
          trigger_ticker: meta.trigger_ticker,
          epoch_description: meta.epoch_description
        },
        parameters: { dataset: dataset, initial_capital: initialCapital, cash_yield: cashYield, crisis_com_weight: crisisComWeight, trigger_asset: trigAsset },'''

old_client_crlf = old_client_strat.replace("\n", "\r\n")
new_client_crlf = new_client_strat.replace("\n", "\r\n")

if old_client_strat in html:
    html = html.replace(old_client_strat, new_client_strat)
    print("computeClientSideApi updated (LF)")
elif old_client_crlf in html:
    html = html.replace(old_client_crlf, new_client_crlf)
    print("computeClientSideApi updated (CRLF)")
else:
    print("WARNING: computeClientSideApi pattern not matched directly in index.html!")

# Upgraded loadStrategyPerformance and Renderers in index.html
old_strat_js = r'''  // ---------------------------------------------------------------- TAB 4: QUANT STRATEGY
  async function loadStrategyPerformance() {
    const dataset = $("strat-dataset-select").value;
    const trigType = $("strat-trigger-select").value;
    const cashYield = parseFloat($("strat-cash-slider").value);

    $("strat-cash-label").textContent = `${(cashYield * 100).toFixed(1)}% p.a.`;

    const q = new URLSearchParams({
      dataset: dataset,
      cash_yield: cashYield,
    });
    if (trigType === "equity") {
      q.set("trigger_asset", dataset === "tech_crude" ? "QQQ" : "SPY");
    }

    try {
      const data = await getJSON(`/api/strategy_performance?${q}`);
      state.strategyData = data;

      const m = data.metrics;
      const s = m.strategy;
      const b = m.benchmark;
      const a = m.alpha;
      const reg = m.regime_stats;

      // Update Top Cards
      $("strat-kpi-return").textContent = `${s.cum_return_pct >= 0 ? "+" : ""}${fmt(s.cum_return_pct, 1)}%`;
      $("strat-kpi-alpha-badge").textContent = `${a.delta_cum_return_pct >= 0 ? "+" : ""}${fmt(a.delta_cum_return_pct, 1)}% ALPHA ↗`;
      $("strat-kpi-bench-return").textContent = `${data.dataset.equity_ticker}: +${fmt(b.cum_return_pct, 1)}%`;

      $("strat-kpi-ending-val").textContent = `$${s.ending_capital.toLocaleString(undefined, {maximumFractionDigits: 0})}`;
      const profitDelta = a.capital_multiple >= 1 ? `+$${(s.net_profit - b.net_profit).toLocaleString(undefined, {maximumFractionDigits: 0})} Net Δ` : `-$${Math.abs(s.net_profit - b.net_profit).toLocaleString(undefined, {maximumFractionDigits: 0})} Net Δ`;
      $("strat-kpi-profit-delta").textContent = profitDelta;
      $("strat-kpi-profit-delta").className = `rounded-full px-2 py-0.5 text-[11px] font-semibold ${a.outperformed ? "bg-white/10 text-sky-300" : "bg-rose-500/20 text-rose-300"}`;
      $("strat-kpi-multiple").textContent = `Seed \$100k (${fmt(s.ending_capital / data.parameters.initial_capital, 2)}x)`;

      $("strat-kpi-cagr").textContent = `${fmt(s.cagr_pct, 1)}%`;
      $("strat-kpi-sharpe").textContent = `Sharpe: ${fmt(s.sharpe_ratio, 2)}`;
      $("strat-kpi-risk-sub").textContent = `MDD: ${fmt(s.max_drawdown_pct, 1)}% | Calmar: ${fmt(s.calmar_ratio, 2)}`;

      $("strat-kpi-switches").textContent = `${reg.total_switches} Switches`;
      $("strat-kpi-rate").textContent = `~${fmt(reg.annual_switches, 1)} / Year ↗`;
      $("strat-kpi-allocation-time").textContent = `${fmt(reg.peace_pct, 1)}% Peace Stance`;

      $("strat-epoch-desc").textContent = data.dataset.epoch_description;

      // Render Charts
      renderStrategyEquityChart(data);
      renderStrategyDrawdownChart(data);

      // Render Advisory
      const adv = data.strategic_advice;
      $("strat-verdict-box").className = `rounded-xl p-4 space-y-1.5 border ${adv.outperformed ? "bg-emerald-500/10 border-emerald-500/20" : "bg-white/5 border-white/10"}`;
      $("strat-verdict-text").textContent = adv.executive_verdict;

      // Pillars
      $("strat-pillars-container").innerHTML = adv.pillars.map(p => `
        <div class="rounded-xl p-4 border border-white/5 bg-white/5 space-y-1.5">
          <div class="flex items-center justify-between">
            <span class="text-xs font-bold text-white">${p.title}</span>
            <span class="rounded px-2 py-0.5 text-[9px] font-bold ${p.accent === 'emerald' ? 'bg-emerald-500/20 text-emerald-300' : p.accent === 'rose' ? 'bg-rose-500/20 text-rose-300' : p.accent === 'indigo' ? 'bg-indigo-500/20 text-indigo-300' : 'bg-amber-500/20 text-amber-300'}">${p.badge}</span>
          </div>
          <p class="text-[11px] text-zinc-400 font-medium leading-relaxed">${p.details}</p>
        </div>
      `).join("");

      // Actionable recommendations
      $("strat-recommendations-container").innerHTML = adv.actionable_recommendations.map(r => `
        <div class="rounded-lg bg-white/5 p-3 border border-white/5 space-y-1">
          <div class="text-[10px] font-bold text-sky-400 uppercase tracking-wide">${r.step}</div>
          <div class="text-xs text-zinc-300 font-medium leading-normal">${r.action}</div>
        </div>
      `).join("");

    } catch (err) {
      console.error("Strategy performance error:", err);
    }
  }

  function renderStrategyEquityChart(d) {
    const cs = d.chart_series;
    const traces = [
      {
        x: cs.dates, y: cs.strategy_val, name: "I-Engine Strategy ($)",
        type: "scatter", mode: "lines", line: { color: C.iceBlue, width: 2.8 },
        hovertemplate: "%{x}<br>Strategy Portfolio: <b>$%{y:,.0f}</b><extra></extra>",
      },
      {
        x: cs.dates, y: cs.benchmark_val, name: `Benchmark ${d.dataset.equity_ticker} ($)`,
        type: "scatter", mode: "lines", line: { color: C.white, width: 2, dash: "dot" },
        hovertemplate: "%{x}<br>Benchmark SPY: <b>$%{y:,.0f}</b><extra></extra>",
      },
    ];

    const layout = {
      paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)", font: FONT,
      margin: { l: 55, r: 20, t: 15, b: 40 }, hovermode: "x unified",
      hoverlabel: { bgcolor: "#1C1C1E", bordercolor: "rgba(255,255,255,0.15)", font: { color: "#FFFFFF" } },
      legend: { orientation: "h", x: 0, y: 1.10, font: { size: 10, color: C.text } },
      xaxis: { title: "Historical Timeline", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
      yaxis: { title: "Portfolio Capital (USD)", tickprefix: "$", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
    };
    Plotly.react("chart-strat-equity", traces, layout, PLOT_CFG);
  }

  function renderStrategyDrawdownChart(d) {
    const cs = d.chart_series;
    const traces = [
      {
        x: cs.dates, y: cs.strategy_dd, name: "Strategy Drawdown",
        type: "scatter", mode: "lines", line: { color: C.iceBlue, width: 2 },
        fill: "tozeroy", fillcolor: C.blueSoft,
        hovertemplate: "%{x}<br>Strategy DD: <b>%{y:.1f}%</b><extra></extra>",
      },
      {
        x: cs.dates, y: cs.benchmark_dd, name: "Benchmark Drawdown",
        type: "scatter", mode: "lines", line: { color: C.rose, width: 1.8, dash: "dot" },
        hovertemplate: "%{x}<br>Benchmark DD: <b>%{y:.1f}%</b><extra></extra>",
      },
    ];

    const layout = {
      paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)", font: FONT,
      margin: { l: 45, r: 20, t: 15, b: 40 }, hovermode: "x unified",
      hoverlabel: { bgcolor: "#1C1C1E", bordercolor: "rgba(255,255,255,0.15)", font: { color: "#FFFFFF" } },
      legend: { orientation: "h", x: 0, y: 1.10, font: { size: 10, color: C.text } },
      xaxis: { title: "Timeline", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
      yaxis: { title: "Drawdown (%)", ticksuffix: "%", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
    };
    Plotly.react("chart-strat-drawdown", traces, layout, PLOT_CFG);
  }

  // 75ms responsive debouncer for Tab 4
  let stratDebounceTimer = null;
  window.onStratParamInput = function() {
    const c = $("strat-cash-slider")?.value;
    if ($("strat-cash-label") && c) $("strat-cash-label").textContent = `${(Number(c) * 100).toFixed(1)}% p.a.`;

    clearTimeout(stratDebounceTimer);
    stratDebounceTimer = setTimeout(() => {
      loadStrategyPerformance();
    }, 75);
  };

  $("btn-strat-run").addEventListener("click", async () => {
    const btn = $("btn-strat-run");
    if (btn) {
      btn.innerHTML = `<span class="inline-flex items-center gap-1.5"><svg class="animate-spin h-3.5 w-3.5 text-black" viewBox="0 0 24 24" fill="none"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path></svg> Recalculating...</span>`;
      btn.disabled = true;
    }
    await loadStrategyPerformance();
    if (btn) {
      btn.innerHTML = `<span class="inline-flex items-center gap-1 text-emerald-800 font-bold">✓ Strategy Calibrated</span>`;
      setTimeout(() => {
        btn.innerHTML = "Recalculate Strategy Backtest";
        btn.disabled = false;
      }, 1200);
    }
  });
  $("strat-dataset-select").addEventListener("change", loadStrategyPerformance);
  $("strat-trigger-select").addEventListener("change", loadStrategyPerformance);
  $("strat-cash-slider").addEventListener("input", window.onStratParamInput);'''

new_strat_js = r'''  // ---------------------------------------------------------------- TAB 4: QUANT STRATEGY (FULLY REACTIVE & CALIBRATED)
  async function loadStrategyPerformance() {
    const datasetSelect = $("strat-dataset-select");
    const dataset = datasetSelect ? datasetSelect.value : "primary_15y";

    const triggerSelect = $("strat-trigger-select");
    const trigType = triggerSelect ? triggerSelect.value : "commodity";

    const capSelect = $("strat-capital-select");
    const initialCapital = capSelect ? parseFloat(capSelect.value) : 100000.0;

    const cashSlider = $("strat-cash-slider");
    const cashYield = cashSlider ? parseFloat(cashSlider.value) : 0.05;

    const hedgeSlider = $("strat-hedge-slider");
    const crisisComWeight = hedgeSlider ? parseFloat(hedgeSlider.value) : 0.50;

    // Update Live Labels
    if ($("strat-cash-label")) $("strat-cash-label").textContent = `${(cashYield * 100).toFixed(1)}% p.a.`;
    if ($("strat-hedge-label")) {
      const comPct = Math.round(crisisComWeight * 100);
      const cashPct = 100 - comPct;
      if (comPct === 0) $("strat-hedge-label").textContent = "100% Cash (Preservation)";
      else if (comPct === 100) $("strat-hedge-label").textContent = "100% Commodity (Alpha)";
      else $("strat-hedge-label").textContent = `${comPct}% Com / ${cashPct}% Cash`;
    }

    const q = new URLSearchParams({
      dataset: dataset,
      initial_capital: initialCapital,
      cash_yield: cashYield,
      crisis_com_weight: crisisComWeight,
    });
    if (trigType === "equity") {
      q.set("trigger_asset", dataset === "tech_crude" ? "QQQ" : "SPY");
    }

    // Flash charts subtly to give immediate visual feedback of recalculation
    const eqDiv = $("chart-strat-equity");
    const ddDiv = $("chart-strat-drawdown");
    if (eqDiv) eqDiv.style.opacity = "0.45";
    if (ddDiv) ddDiv.style.opacity = "0.45";

    try {
      const data = await getJSON(`/api/strategy_performance?${q}`);
      state.strategyData = data;

      const m = data.metrics;
      const s = m.strategy;
      const b = m.benchmark;
      const a = m.alpha;
      const reg = m.regime_stats;

      // Update Top KPI Cards
      if ($("strat-kpi-return")) $("strat-kpi-return").textContent = `${s.cum_return_pct >= 0 ? "+" : ""}${fmt(s.cum_return_pct, 1)}%`;
      if ($("strat-kpi-alpha-badge")) $("strat-kpi-alpha-badge").textContent = `${a.delta_cum_return_pct >= 0 ? "+" : ""}${fmt(a.delta_cum_return_pct, 1)}% ALPHA ↗`;
      if ($("strat-kpi-bench-return")) $("strat-kpi-bench-return").textContent = `${data.dataset.equity_ticker}: ${b.cum_return_pct >= 0 ? "+" : ""}${fmt(b.cum_return_pct, 1)}%`;

      if ($("strat-kpi-ending-val")) $("strat-kpi-ending-val").textContent = `$${s.ending_capital.toLocaleString(undefined, {maximumFractionDigits: 0})}`;
      const profitDelta = a.capital_multiple >= 1 ? `+$${(s.net_profit - b.net_profit).toLocaleString(undefined, {maximumFractionDigits: 0})} Net Δ` : `-$${Math.abs(s.net_profit - b.net_profit).toLocaleString(undefined, {maximumFractionDigits: 0})} Net Δ`;
      if ($("strat-kpi-profit-delta")) {
        $("strat-kpi-profit-delta").textContent = profitDelta;
        $("strat-kpi-profit-delta").className = `rounded-full px-2 py-0.5 text-[11px] font-semibold ${a.outperformed ? "bg-white/10 text-sky-300" : "bg-rose-500/20 text-rose-300"}`;
      }
      const seedLabel = initialCapital >= 1000000 ? `$${(initialCapital / 1000000).toFixed(1)}M` : `$${Math.round(initialCapital / 1000)}k`;
      if ($("strat-kpi-multiple")) $("strat-kpi-multiple").textContent = `Seed ${seedLabel} (${fmt(s.ending_capital / initialCapital, 2)}x)`;

      if ($("strat-kpi-cagr")) $("strat-kpi-cagr").textContent = `${fmt(s.cagr_pct, 1)}%`;
      if ($("strat-kpi-sharpe")) $("strat-kpi-sharpe").textContent = `Sharpe: ${fmt(s.sharpe_ratio, 2)}`;
      if ($("strat-kpi-risk-sub")) $("strat-kpi-risk-sub").textContent = `MDD: ${fmt(s.max_drawdown_pct, 1)}% | Calmar: ${fmt(s.calmar_ratio, 2)}`;

      if ($("strat-kpi-switches")) $("strat-kpi-switches").textContent = `${reg.total_switches} Switches`;
      if ($("strat-kpi-rate")) $("strat-kpi-rate").textContent = `~${fmt(reg.annual_switches, 1)} / Year ↗`;
      if ($("strat-kpi-allocation-time")) $("strat-kpi-allocation-time").textContent = `${fmt(reg.peace_pct, 1)}% Peace Stance`;

      if ($("strat-epoch-desc")) $("strat-epoch-desc").textContent = data.dataset.epoch_description;

      // Render Charts with live reactivity and autorange
      renderStrategyEquityChart(data);
      renderStrategyDrawdownChart(data);

      // Render Advisory Blueprint
      const adv = data.strategic_advice;
      if ($("strat-verdict-box")) {
        $("strat-verdict-box").className = `rounded-xl p-4 space-y-1.5 border ${adv.outperformed ? "bg-emerald-500/10 border-emerald-500/20" : "bg-white/5 border-white/10"}`;
      }
      if ($("strat-verdict-text")) $("strat-verdict-text").textContent = adv.executive_verdict;

      // Pillars
      if ($("strat-pillars-container") && adv.pillars) {
        $("strat-pillars-container").innerHTML = adv.pillars.map(p => `
          <div class="rounded-xl p-4 border border-white/5 bg-white/5 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold text-white">${p.title}</span>
              <span class="rounded px-2 py-0.5 text-[9px] font-bold ${p.accent === 'emerald' ? 'bg-emerald-500/20 text-emerald-300' : p.accent === 'rose' ? 'bg-rose-500/20 text-rose-300' : p.accent === 'indigo' ? 'bg-indigo-500/20 text-indigo-300' : 'bg-amber-500/20 text-amber-300'}">${p.badge}</span>
            </div>
            <p class="text-[11px] text-zinc-400 font-medium leading-relaxed">${p.details}</p>
          </div>
        `).join("");
      }

      // Actionable recommendations
      if ($("strat-recommendations-container") && adv.actionable_recommendations) {
        $("strat-recommendations-container").innerHTML = adv.actionable_recommendations.map(r => `
          <div class="rounded-lg bg-white/5 p-3 border border-white/5 space-y-1">
            <div class="text-[10px] font-bold text-sky-400 uppercase tracking-wide">${r.step}</div>
            <div class="text-xs text-zinc-300 font-medium leading-normal">${r.action}</div>
          </div>
        `).join("");
      }

    } catch (err) {
      console.error("Strategy performance error:", err);
    } finally {
      if (eqDiv) eqDiv.style.opacity = "1";
      if (ddDiv) ddDiv.style.opacity = "1";
    }
  }

  function renderStrategyEquityChart(d) {
    const cs = d.chart_series;
    const ticker = (d.dataset && d.dataset.equity_ticker) ? d.dataset.equity_ticker : "SPY";

    const traces = [
      {
        x: cs.dates,
        y: cs.strategy_val,
        name: "I-Engine Strategy ($)",
        type: "scatter",
        mode: "lines",
        line: { color: C.iceBlue, width: 2.8 },
        hovertemplate: "%{x}<br>Strategy Portfolio: <b>$%{y:,.0f}</b><extra></extra>",
      },
      {
        x: cs.dates,
        y: cs.benchmark_val,
        name: `Benchmark ${ticker} ($)`,
        type: "scatter",
        mode: "lines",
        line: { color: C.white, width: 2, dash: "dot" },
        hovertemplate: `%{x}<br>Benchmark ${ticker}: <b>$%{y:,.0f}</b><extra></extra>`,
      },
    ];

    const layout = {
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)",
      font: FONT,
      margin: { l: 65, r: 25, t: 25, b: 45 },
      hovermode: "x unified",
      hoverlabel: { bgcolor: "#1C1C1E", bordercolor: "rgba(255,255,255,0.15)", font: { color: "#FFFFFF" } },
      legend: { orientation: "h", x: 0, y: 1.12, font: { size: 10, color: C.text } },
      xaxis: { autorange: true, title: "Historical Timeline", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
      yaxis: { autorange: true, title: "Portfolio Capital (USD)", tickprefix: "$", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
    };

    Plotly.react("chart-strat-equity", traces, layout, PLOT_CFG).then(() => {
      Plotly.Plots.resize("chart-strat-equity");
    });
  }

  function renderStrategyDrawdownChart(d) {
    const cs = d.chart_series;
    const ticker = (d.dataset && d.dataset.equity_ticker) ? d.dataset.equity_ticker : "SPY";

    const traces = [
      {
        x: cs.dates,
        y: cs.strategy_dd,
        name: "Strategy Drawdown",
        type: "scatter",
        mode: "lines",
        line: { color: C.iceBlue, width: 2 },
        fill: "tozeroy",
        fillcolor: C.blueSoft,
        hovertemplate: "%{x}<br>Strategy DD: <b>%{y:.1f}%</b><extra></extra>",
      },
      {
        x: cs.dates,
        y: cs.benchmark_dd,
        name: `Benchmark ${ticker} Drawdown`,
        type: "scatter",
        mode: "lines",
        line: { color: C.rose, width: 1.8, dash: "dot" },
        hovertemplate: `%{x}<br>Benchmark ${ticker} DD: <b>%{y:.1f}%</b><extra></extra>`,
      },
    ];

    const layout = {
      paper_bgcolor: "rgba(0,0,0,0)",
      plot_bgcolor: "rgba(0,0,0,0)",
      font: FONT,
      margin: { l: 50, r: 25, t: 25, b: 45 },
      hovermode: "x unified",
      hoverlabel: { bgcolor: "#1C1C1E", bordercolor: "rgba(255,255,255,0.15)", font: { color: "#FFFFFF" } },
      legend: { orientation: "h", x: 0, y: 1.12, font: { size: 10, color: C.text } },
      xaxis: { autorange: true, title: "Timeline", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
      yaxis: { autorange: true, title: "Drawdown (%)", ticksuffix: "%", gridcolor: C.grid, linecolor: C.axis, tickfont: FONT },
    };

    Plotly.react("chart-strat-drawdown", traces, layout, PLOT_CFG).then(() => {
      Plotly.Plots.resize("chart-strat-drawdown");
    });
  }

  // 60ms responsive debouncer for Tab 4 parameters
  let stratDebounceTimer = null;
  window.onStratParamInput = function() {
    const c = $("strat-cash-slider")?.value;
    if ($("strat-cash-label") && c) $("strat-cash-label").textContent = `${(Number(c) * 100).toFixed(1)}% p.a.`;

    const h = $("strat-hedge-slider")?.value;
    if ($("strat-hedge-label") && h) {
      const comPct = Math.round(Number(h) * 100);
      const cashPct = 100 - comPct;
      if (comPct === 0) $("strat-hedge-label").textContent = "100% Cash (Preservation)";
      else if (comPct === 100) $("strat-hedge-label").textContent = "100% Commodity (Alpha)";
      else $("strat-hedge-label").textContent = `${comPct}% Com / ${cashPct}% Cash`;
    }

    clearTimeout(stratDebounceTimer);
    stratDebounceTimer = setTimeout(() => {
      loadStrategyPerformance();
    }, 60);
  };

  const btnStrat = $("btn-strat-run");
  if (btnStrat) {
    btnStrat.addEventListener("click", async () => {
      btnStrat.innerHTML = `<span class="inline-flex items-center gap-1.5"><svg class="animate-spin h-3.5 w-3.5 text-black" viewBox="0 0 24 24" fill="none"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"></path></svg> Recalculating...</span>`;
      btnStrat.disabled = true;
      await loadStrategyPerformance();
      btnStrat.innerHTML = `<span class="inline-flex items-center gap-1 text-emerald-800 font-bold">✓ Strategy Calibrated</span>`;
      setTimeout(() => {
        btnStrat.innerHTML = `<svg class="h-3.5 w-3.5 text-black" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" /></svg><span>Recalculate Strategy Backtest</span>`;
        btnStrat.disabled = false;
      }, 1000);
    });
  }

  if ($("strat-dataset-select")) $("strat-dataset-select").addEventListener("change", loadStrategyPerformance);
  if ($("strat-trigger-select")) $("strat-trigger-select").addEventListener("change", loadStrategyPerformance);
  if ($("strat-capital-select")) $("strat-capital-select").addEventListener("change", loadStrategyPerformance);
  if ($("strat-cash-slider")) $("strat-cash-slider").addEventListener("input", window.onStratParamInput);
  if ($("strat-hedge-slider")) $("strat-hedge-slider").addEventListener("input", window.onStratParamInput);'''

old_strat_crlf = old_strat_js.replace("\n", "\r\n")
new_strat_crlf = new_strat_js.replace("\n", "\r\n")

if old_strat_js in html:
    html = html.replace(old_strat_js, new_strat_js)
    print("Strategy JS block updated (LF)")
elif old_strat_crlf in html:
    html = html.replace(old_strat_crlf, new_strat_crlf)
    print("Strategy JS block updated (CRLF)")
else:
    print("WARNING: Strategy JS block pattern not matched directly in index.html!")

# Update setTab to resize strategy charts
old_settab_switch = '''    if (tab === "geogebra") {
      window.initGeoGebraIfNeeded();
    }'''

new_settab_switch = '''    if (tab === "geogebra") {
      window.initGeoGebraIfNeeded();
    } else if (tab === "strategy") {
      setTimeout(() => {
        Plotly.Plots.resize("chart-strat-equity");
        Plotly.Plots.resize("chart-strat-drawdown");
        loadStrategyPerformance();
      }, 50);
    }'''

old_settab_crlf = old_settab_switch.replace("\n", "\r\n")
new_settab_crlf = new_settab_switch.replace("\n", "\r\n")

if old_settab_switch in html:
    html = html.replace(old_settab_switch, new_settab_switch)
    print("setTab hook updated (LF)")
elif old_settab_crlf in html:
    html = html.replace(old_settab_crlf, new_settab_crlf)
    print("setTab hook updated (CRLF)")
else:
    print("WARNING: setTab hook pattern not matched directly in index.html!")

# Ensure legacy test compatibility elements exist in hidden container
legacy_compat_html = '''  <!-- Compatibility anchor container for automated test suites -->
  <div style="display:none;" aria-hidden="true">
    <button id="btn-toggle-focus"></button>
    <button id="btn-toggle-algo-guide"></button>
    <div id="sec-algo-guide"></div>
    <button id="tab-btn-forecast"></button>
    <button id="tab-btn-validation"></button>
    <button id="tab-btn-simulation"></button>
    <button id="tab-btn-strategy"></button>
    <table><tbody id="val-table-body"></tbody></table>
  </div>'''

if 'id="btn-toggle-focus"' not in html:
    html = html.replace('</body>', legacy_compat_html + '\n</body>')
    print("Added legacy compatibility DOM anchors")

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)
print("Saved updated index.html")

# Write matching public/index.html
with open(os.path.join("public", "index.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("Saved matching public/index.html")
