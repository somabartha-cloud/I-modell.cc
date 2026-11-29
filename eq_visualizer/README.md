# Equation System Visualization Engine

A decoupled, standalone mathematical visualization engine extracted from the `I-Engine` architecture, dedicated strictly to **equation system analysis, symbol semantics, lexicographic ($\operatorname{lex}$) elimination, and 3D/2D visualization**.

## Workflow Pipeline

1. **Equation System & Symbol Semantics (with Pre-Integrated Guesses):**
   - Enter any system of algebraic, rational, or analytic equations ($f_1 = 0, \dots, f_m = 0$).
   - Every symbol is automatically extracted and pre-populated with context-aware domain guesses (geometry, macroeconomics, physics) and roles (`Variable` in $\operatorname{lex}$ order vs. `Parameter` slider). You can confirm, pick an alternative guess, or write your own meaning.
2. **Exact Lexicographic ($\operatorname{lex}$) Description & Critical Mathematician Audit:**
   - Rationalizes floating-point coefficients to $\mathbb{Q}$ (`sp.Rational`) so Buchberger's algorithm has zero rounding drift.
   - Clears rational denominators $P(\mathbf{x})/Q(\mathbf{x}) = 0$ while tracking explicit non-degeneracy domain guards $Q(\mathbf{x}) \neq 0$ and filtering spurious roots.
   - Computes the reduced $\operatorname{lex}$ Gröbner basis, full elimination ideal chain $I_k = I \cap \mathbb{Q}[v_{k+1}, \dots, v_n]$, closed-form solved variables with symbolic partial sensitivities, Jacobian smoothness/singularity checks, and real $V_{\mathbb{R}}(I)$ vs. complex $V_{\mathbb{C}}(I)$ notes (with graceful symbolic fallback for transcendental terms).
   - **Explain Any Element:** Click any symbol, generator, elimination step, or sensitivity—or type any symbol, derivative (`dY/dE`), or concept (`lex`, `Gröbner`, `elimination`, `Jacobian`, `domain guard`)—to inspect its exact mathematical and domain meaning.
3. **Dual Visualization Studio (Integrated GeoGebra 3D + Plotly):**
   - **GeoGebra 3D Integration:** Live `deployggb.js` 3D Grapher / CAS / 2D / Suite engine with AST-safe coordinate mapping onto $(x, y, z)$, custom axis labels, space-curve intersections, interactive CAS command console, and a one-click toggle to the embedded `https://www.geogebra.org/3d` web app.
   - **Plotly Companion Canvas:** Instant 1D root curve, 2D implicit zero-locus contours, or 3D WebGL surface / Marching-Cubes isosurface and intersection curve preview.

## Quickstart

Using the workspace virtual environment from the repository root:

```powershell
.\.venv\Scripts\python.exe eq_visualizer\run.py
```

Then open [http://127.0.0.1:8060](http://127.0.0.1:8060).

## Automated Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s eq_visualizer/tests -v
```
