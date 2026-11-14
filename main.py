"""
I-Engine: Macroeconomic Geometry & Decomposition -- FastAPI service.

Regime-Switching Meta-Architecture:
- Real-Time Hurst Exponent & Volatility Jump Detection
- Deterministic Groebner Geometry (Trend-Tracking) vs Wavelet MaxEnt (Structural Shock)
- Historical Crisis Validation with Ground Truth Real GDP

Run:
    uvicorn main:app --reload
Then open http://127.0.0.1:8000
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from data_engine import DataEngine
from detector import RegimeDetector
from engine import IEngine
from strategy_engine import StrategyEngine

BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "index.html"

app = FastAPI(
    title="I-Engine: Macroeconomic Geometry & Decomposition",
    version="2.1.0",
    description="Regime-Switching Meta-Architecture: Trend-Tracking Groebner Variety vs Structural Shock Wavelet-MaxEnt with Real-Time Hurst Exponent & Historical Validation.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1024)

class AntiCrawlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive, nosnippet"
        if request.url.path == "/" or request.url.path.endswith((".html", ".js")):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response


app.add_middleware(AntiCrawlerMiddleware)


engine = IEngine()
detector = RegimeDetector()
data_engine = DataEngine(engine=engine, detector=detector)
strategy_engine = StrategyEngine()


# --------------------------------------------------------------------------- #
# Cached computations for variety geometry & baseline simulation
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=512)
def _simulate(A: float, sigma: float, lambda_entropy: float) -> dict[str, Any]:
    return engine.simulate(A=A, sigma=sigma, lambda_entropy=lambda_entropy)


@lru_cache(maxsize=128)
def _surface(lambda_entropy: float, n: int, E_max: float) -> dict[str, Any]:
    return engine.surface(
        lambda_entropy=lambda_entropy,
        n_E=n,
        n_G=max(10, int(n * 0.8)),
        E_range=(15.0, E_max),
    )


@lru_cache(maxsize=32)
def _backtest(lambda_adaptive: float) -> dict[str, Any]:
    return engine.backtest(lambda_adaptive=lambda_adaptive)


# --------------------------------------------------------------------------- #
# Core Web Route
# --------------------------------------------------------------------------- #
@app.get("/robots.txt", response_class=PlainTextResponse, include_in_schema=False)
def robots_txt() -> str:
    return "User-agent: *\nDisallow: /\n"


@app.get("/", include_in_schema=False)
def index() -> Response:
    if not INDEX_FILE.exists():
        raise HTTPException(status_code=500, detail="index.html not found next to main.py")
    content = INDEX_FILE.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="text/html",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0",
        },
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": "2.1.0", "architecture": "regime_switching_meta"}


# --------------------------------------------------------------------------- #
# Real-Time Regime & Forecasting Endpoints
# --------------------------------------------------------------------------- #
@app.get("/api/forecast")
def forecast(
    asset: str = Query("NG=F", description="Energy asset ticker: NG=F (Natural Gas), BZ=F (Brent), CL=F (WTI)"),
    horizon_months: int = Query(12, ge=6, le=24, description="Forecast horizon in months"),
    lambda_entropy: float = Query(0.35, ge=0.0, le=5.0, description="Entropy elasticity lambda"),
    G_fiscal: float = Query(17.0, ge=5.0, le=50.0, description="Fiscal policy expenditure G"),
) -> JSONResponse:
    """
    12-month forward projection based on live market data and active regime:
    - If TREND_TRACKING: projects the deterministic Groebner baseline variety.
    - If STRUCTURAL_SHOCK: projects the Wavelet Morlet decay and MaxEnt recovery.
    """
    result = data_engine.forecast(
        asset=asset,
        horizon_months=horizon_months,
        lambda_entropy=lambda_entropy,
        G_fiscal=G_fiscal,
    )
    return JSONResponse(result)


@app.get("/api/historical_series")
def historical_series(
    event: str = Query("2022", description="Historical crisis identifier (e.g. 2022, 2008, 1973)"),
    event_id: str | None = Query(None, description="Alias for event"),
    lambda_entropy: float = Query(0.35, ge=0.0, le=5.0, description="Entropy elasticity lambda"),
) -> JSONResponse:
    """
    Official historical time-series validation for major energy crises.
    Returns 3 matched arrays:
      1. Official Ground Truth Real GDP
      2. Rigid Model Prediction (ignoring Regime Switcher & Entropy)
      3. I-Engine Prediction (using Regime Switcher + Wavelet-MaxEnt)
    """
    ev = event_id or event
    result = data_engine.get_historical_series(
        event=ev,
        lambda_entropy=lambda_entropy,
    )
    return JSONResponse(result)


@app.get("/api/live_quotes")
def live_quotes(force_refresh: bool = Query(False, description="Bypass quote cache")) -> JSONResponse:
    quotes = data_engine.fetch_live_quotes(force_refresh=force_refresh)
    return JSONResponse(quotes)


# --------------------------------------------------------------------------- #
# Static Variety & Groebner Endpoints
# --------------------------------------------------------------------------- #
@app.get("/api/surface")
def surface(
    lambda_entropy: float = Query(0.35, ge=0.0, le=5.0, description="Entropy elasticity of the variety sheet"),
    resolution: int = Query(45, ge=10, le=120, description="Grid points along the E axis"),
    E_max: float = Query(80.0, ge=25.0, le=400.0, description="Upper bound of the E axis"),
) -> JSONResponse:
    """Returns 3D coordinate grids (E, G, Y) to render the Groebner surface."""
    return JSONResponse(_surface(round(lambda_entropy, 6), resolution, float(round(E_max))))


@app.get("/api/simulate")
def simulate(
    A: float = Query(30.0, ge=0.0, le=300.0, description="Shock magnitude (E-index points)"),
    sigma: float = Query(4.0, gt=0.0, le=20.0, description="Shock duration (Gaussian width)"),
    lambda_entropy: float = Query(0.35, ge=0.0, le=5.0, description="Entropy elasticity"),
) -> JSONResponse:
    """Wavelet shock decomposition time paths t in [0, 35]."""
    result = _simulate(round(A, 6), round(sigma, 6), round(lambda_entropy, 6))
    return JSONResponse(result)


@app.get("/api/backtest")
def backtest(
    lambda_adaptive: float = Query(IEngine.LAMBDA_ADAPTIVE, ge=0.0, le=5.0),
) -> JSONResponse:
    """10 historical shocks benchmark matrix from Backtesting-I modell.docx."""
    return JSONResponse(_backtest(round(lambda_adaptive, 6)))


# --------------------------------------------------------------------------- #
# Quantitative Strategy & Multi-Epoch Backtest Endpoints
# --------------------------------------------------------------------------- #
@app.get("/api/strategy_performance")
def strategy_performance(
    dataset: str = Query("primary_15y", description="Dataset identifier: primary_15y, epoch_2000_2011, tech_crude, nvidia_scandal, sp500_leaders, sp500_wfo_mc"),
    trigger_asset: str | None = Query(None, description="Optional override for trigger asset (e.g. SPY, NG=F, QQQ, BZ=F)"),
    initial_capital: float = Query(100000.0, ge=1000.0, le=10000000.0, description="Starting capital USD"),
    cash_yield: float = Query(0.05, ge=0.0, le=0.25, description="Annualized cash yield during crisis stance"),
    rf_hurdle: float = Query(0.02, ge=0.0, le=0.15, description="Annualized risk-free hurdle rate for Sharpe ratio"),
    crisis_com_weight: float = Query(0.50, ge=-1.0, le=1.0, description="Commodity weight (0..1) or Tactical Hurst-Short (-1..0) during crisis stance"),
) -> JSONResponse:
    """
    Backtests the dynamic Regime-Switching strategy across historical epochs:
    - Calculates equity curves, drawdowns, and institutional performance metrics.
    - Compares I-Engine dynamic allocation against Buy & Hold benchmark.
    - Delivers structured quantitative investment strategy advisory commentary.
    """
    weight = getattr(crisis_com_weight, 'default', crisis_com_weight)
    try:
        weight = float(weight)
    except Exception:
        weight = 0.50

    res = strategy_engine.run_strategy_backtest(
        dataset_id=dataset,
        trigger_asset=trigger_asset,
        initial_capital=initial_capital,
        cash_yield_annual=cash_yield,
        rf_hurdle_annual=rf_hurdle,
        crisis_com_weight=weight,
    )
    return JSONResponse(res)



# --------------------------------------------------------------------------- #
# Mount Hilbert-Gröbner Lab Portal & API Router
# --------------------------------------------------------------------------- #
from math_lab.api import router as math_lab_router

app.include_router(math_lab_router)

MATH_LAB_INDEX = BASE_DIR / "math_lab" / "static" / "index.html"


@app.get("/math-lab")
def serve_math_lab():
    """Serves the Hilbert-Gröbner Lab interactive mathematical visualization portal."""
    if MATH_LAB_INDEX.exists():
        return FileResponse(MATH_LAB_INDEX)
    raise HTTPException(status_code=404, detail="Hilbert-Gröbner Lab UI not found")
