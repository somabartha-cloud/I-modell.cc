"""
Standalone Equation System Visualization Engine — FastAPI Application.

Completely decoupled sub-project using the same core stack as the main site:
FastAPI + Uvicorn + SymPy + NumPy + SnowUI / KaTeX / Plotly / GeoGebra 3D.

Run from workspace root:
    python eq_visualizer/run.py
or from inside eq_visualizer/:
    python run.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

# Allow running both as `eq_visualizer.main` from parent dir and `main` from inside eq_visualizer/
THIS_DIR = Path(__file__).resolve().parent
PARENT_DIR = THIS_DIR.parent
if str(PARENT_DIR) not in sys.path:
    sys.path.insert(0, str(PARENT_DIR))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from eq_visualizer.engine import EquationVisualizationEngine

app = FastAPI(
    title="Equation System Visualization Engine",
    description="Lexicographic (lex) Algebraic Reduction, Symbol Semantics & Integrated GeoGebra 3D + Plotly Studio",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1024)

STATIC_DIR = THIS_DIR / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

engine = EquationVisualizationEngine()


# --------------------------------------------------------------------------- #
# Request Schemas
# --------------------------------------------------------------------------- #
class SymbolItem(BaseModel):
    name: str
    role: str = "variable"  # "variable" | "parameter"
    value: float = 1.0
    meaning: str = ""


class GuessSymbolsRequest(BaseModel):
    equations: list[str] = Field(
        default_factory=lambda: ["0.5*r + 0.4*Y + 1.2*E - G = 0", "-r + 0.5*Y - 50 = 0"]
    )
    existing_symbols: list[dict[str, Any]] | None = None


class AnalyzeSystemRequest(BaseModel):
    equations: list[str] = Field(
        default_factory=lambda: ["0.5*r + 0.4*Y + 1.2*E - G = 0", "-r + 0.5*Y - 50 = 0"]
    )
    symbols: list[dict[str, Any]] | None = None
    domain: list[float] = Field(default_factory=lambda: [5.0, 60.0])
    axis_vars: list[str] | None = None
    slice_values: dict[str, float] | None = None
    resolution: int = Field(default=28, ge=14, le=50)


class ExplainRequest(BaseModel):
    query: str
    equations: list[str]
    symbols: list[dict[str, Any]] | None = None
    domain: list[float] = Field(default_factory=lambda: [-4.0, 4.0])
    axis_vars: list[str] | None = None
    slice_values: dict[str, float] | None = None


# --------------------------------------------------------------------------- #
# Routes
# --------------------------------------------------------------------------- #
@app.get("/", include_in_schema=False)
def serve_index() -> FileResponse:
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="static/index.html not found")
    return FileResponse(
        index_file,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
        },
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "engine": "eq_visualizer", "version": "1.0.0"}


@app.get("/api/presets")
def get_presets() -> dict[str, Any]:
    return {"presets": engine.get_presets()}


@app.post("/api/symbols/guess")
def guess_symbols(req: GuessSymbolsRequest) -> dict[str, Any]:
    try:
        return engine.parse_and_guess_symbols(
            equations=req.equations,
            existing_symbols=req.existing_symbols,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Symbol parsing error: {exc}") from exc


@app.post("/api/analyze")
def analyze_system(req: AnalyzeSystemRequest) -> dict[str, Any]:
    try:
        return engine.analyze_system(
            equations=req.equations,
            symbols_config=req.symbols,
            domain=req.domain,
            axis_vars=req.axis_vars,
            slice_values=req.slice_values,
            resolution=req.resolution,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"System analysis error: {exc}") from exc


@app.post("/api/explain")
def explain_item(req: ExplainRequest) -> dict[str, Any]:
    try:
        return engine.explain_query(
            query=req.query,
            equations=req.equations,
            symbols_config=req.symbols,
            domain=req.domain,
            axis_vars=req.axis_vars,
            slice_values=req.slice_values,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Explanation error: {exc}") from exc
