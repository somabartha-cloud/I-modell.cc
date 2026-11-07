"""
Convenience launcher for the Hilbert-Gröbner Lab platform.
Run with: python run_math_lab.py
"""

import sys
import subprocess

if __name__ == "__main__":
    print("================================================================")
    print(" 🏛️  Hilbert-Gröbner Lab: Math & Operator Visualization Platform")
    print("================================================================")
    print("Starting server at http://127.0.0.1:8050 ...")
    
    python_exe = sys.executable
    cmd = [python_exe, "-m", "uvicorn", "math_lab.main:app", "--host", "127.0.0.1", "--port", "8050", "--reload"]
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\nServer stopped.")
