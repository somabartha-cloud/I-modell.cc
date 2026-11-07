"""
Hilbert-Gröbner Lab: Standalone Application Entrypoint.
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from math_lab.api import router as math_lab_router

app = FastAPI(
    title="Hilbert-Gröbner Lab",
    description="Interactive Visualization Platform for Gröbner Bases, L² Hilbert Space, and Operator Theory",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(math_lab_router)

STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Hilbert-Gröbner Lab API is active. Static UI not yet deployed."}


@app.get("/health")
def health_check():
    return {"status": "ok", "platform": "Hilbert-Gröbner Lab", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("math_lab.main:app", host="127.0.0.1", port=8050, reload=True)
