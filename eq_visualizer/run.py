"""
One-command launcher for the standalone Equation System Visualization Engine.

Usage:
    python eq_visualizer/run.py
or:
    cd eq_visualizer && python run.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root_dir = Path(__file__).resolve().parent.parent
    print("======================================================================")
    print(" 📐 Equation System Visualization Engine (Lex + GeoGebra 3D + Plotly)")
    print("======================================================================")
    print("Starting server at http://127.0.0.1:8060 ...")
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "eq_visualizer.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8060",
        "--reload",
    ]
    try:
        subprocess.run(cmd, cwd=str(root_dir))
    except KeyboardInterrupt:
        print("\nServer stopped.")
