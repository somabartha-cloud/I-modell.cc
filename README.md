# Hilbert–Gröbner Lab & I-Engine Quantitative Sandbox

[![Firebase Hosting](https://img.shields.io/badge/Firebase-Hosting%20Live-orange?logo=firebase)](https://i-engine-c7609.web.app)
[![Math Lab](https://img.shields.io/badge/Math%20Lab-Live-black?logo=sympy)](https://i-engine-c7609.web.app/math-lab)
[![FastAPI](https://img.shields.io/badge/FastAPI-2.1.0-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg?logo=python)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-45%20passed-brightgreen.svg)](#-automated-test-suites)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A dual-module computational platform combining:
1. **Hilbert–Gröbner Lab (`math_lab/` & `eq_visualizer/`):** An interactive mathematical workbench for multivariate polynomial ideals, step-by-step Buchberger Gröbner basis computation, 3D real algebraic varieties, $L^2([a,b])$ orthogonal projections, and 1D Schrödinger spectral theory.
2. **I-Engine Macroeconomic & Regime-Switching Sandbox (`engine.py`, `detector.py`, `strategy_engine.py`):** An exploratory macroeconomic equilibrium simulator and regime-switching backtest framework based on Variance-Ratio Hurst memory estimation and downside semivariance jump detection.

* **Live Macroeconomic Sandbox:** [https://i-engine-c7609.web.app](https://i-engine-c7609.web.app) (Mirror: [https://i-engine-macro.web.app](https://i-engine-macro.web.app))
* **Live Hilbert–Gröbner Math Lab:** [https://i-engine-c7609.web.app/math-lab](https://i-engine-c7609.web.app/math-lab)

---

## Part I — Hilbert–Gröbner Lab (`math_lab/` & `eq_visualizer/`)

An interactive computational and educational workbench implemented in Python (`SymPy`, `NumPy`, `SciPy`) and WebGL (`Plotly`), organized into four workstations:

1. **Multivariate Polynomial Ideals, Gröbner Bases & 3D Algebraic Varieties (`math_lab/algebra_engine.py`):**
   * Step-by-step **Buchberger's algorithm** with explicit $S$-polynomial reduction traces.
   * Monomial orderings (`lex`, `grlex`, `grevlex`), reduced Gröbner bases, elimination ideals $I \cap \mathbb{K}[x_i, \dots]$, leading monomial ideals $\mathrm{in}(I)$, and standard monomial bases of $\mathbb{K}[x]/I$.
   * Interactive 3D WebGL isosurface rendering of real algebraic varieties $V(I) \subset \mathbb{R}^3$ (including the Clebsch diagonal cubic surface with 27 lines, Whitney umbrella, and Kummer nodal quartic).
2. **$L^2([a,b])$ Hilbert Spaces & Orthogonal Projections (`math_lab/hilbert_engine.py`):**
   * Step-by-step Gram–Schmidt orthonormalization, orthogonal series approximations (Legendre, Chebyshev, Fourier, Morlet wavelets), and numerical verification of Parseval's identity.
3. **Self-Adjoint Spectral Theory & Uncertainty:**
   * Finite-difference 1D Schrödinger Hamiltonian eigensolver for harmonic, double-well, and periodic potentials, paired with wavepacket time evolution and live evaluation of $\Delta x \cdot \Delta p \ge \hbar / 2$.
4. **The Algebraic–Hilbert Bridge (Stickelberger's Theorem):**
   * Finite-dimensional quotient algebra $\mathbb{C}[x]/I$ equipped with trace inner products, Gram matrix visualization, multiplication operators $M_{f}$, and zero-dimensional variety root recovery from operator eigenvalues.

---

## Part II — I-Engine Macroeconomic & Regime-Switching Sandbox

```mermaid
flowchart TD
    A["Historical Market & Energy Series (NG=F, BZ=F, SPY, Tech Basket)"] --> B["Regime Classifier (Variance-Ratio Hurst H_VR + Downside Jump Index SVJI)"]
    B -->|"H_VR >= 0.50 & SVJI <= 1.35 (Trend Regime)"| C["1. Rigid IS-LM Equilibrium Surface<br/>b_eff = b_base"]
    B -->|"H_VR < 0.45 or SVJI > 2.00 (Stress Regime)"| D["2. Damped Shock Envelope & Logarithmic Adaptation<br/>b_eff = b_base / (1 + λ ln(E/E0))"]
    C --> E["Analytical Equilibrium Trajectory Y*(t)"]
    D --> E
    E --> F["Exploratory Regime-Switching Allocation Backtest"]
```

### 1. Analytical IS–LM Equilibrium Surface with Energy Cost Transmission
Eliminating the interest rate $r$ from the two-equation linear IS–LM specification yields the reduced-form equilibrium output plane over $(G, E)$:
$$Y^*(t) = \frac{h \cdot M + a \cdot G(t) - a \cdot b_{\text{eff}}(t) \cdot E(t)}{h(1 - c) + a \cdot k}$$

### 2. Parametric Energy-Shock Envelope & Logarithmic Transmission Damping
To model stylized energy supply shocks (calibrated against historical oil and gas episodes in `engine.py`), exogenous shock trajectories are parameterized via a Gaussian-windowed oscillatory (Morlet-type) envelope:
$$E(t) = \max\left(E_{\text{floor}}, \, E_{\text{base}} + A \cdot e^{-\frac{(t - t_0)^2}{2\sigma^2}} \cdot \cos(\omega(t - t_0))\right)$$
Under stress regimes, input substitution and policy dampening are modeled through a logarithmic attenuation of the energy-transmission coefficient:
$$b_{\text{eff}}(t) = \frac{b_{\text{base}}}{1 + \lambda \cdot \ln\left(\max\left(1, \, \frac{E(t)}{E_{\text{base}}}\right)\right)}$$

### 3. Rolling Variance-Ratio Hurst Estimator ($H_{\mathrm{VR}}$) & Downside Semivariance Jump Index ($\mathrm{SVJI}$)
* **Variance-Ratio Scaling Exponent ($H_{\mathrm{VR}}$):** Rolling multi-horizon variance ratio used as a fast proxy for return persistence vs. mean-reverting turbulence:
  $$H_{\mathrm{VR}}(t) = \frac{1}{2} \left(1 + \frac{\ln(\mathrm{VR}(k))}{\ln(k)}\right), \quad \mathrm{VR}(k) = \frac{\mathrm{Var}(r_{t}^{(k)})}{k \cdot \mathrm{Var}(r_{t}^{(1)})}$$
* **Asymmetric Downside Semivariance Jump Index ($\mathrm{SVJI}$):** Restricts jump detection to negative returns $\min(0, r_{\tau})$ so positive earnings gaps do not trigger defensive de-risking.

---

## Exploratory Backtest & Methodological Limitations

Signals in `sp500_leaders_quant.py` and `strategy_engine.py` are lagged by one period ($t - 1$) to avoid direct lookahead in return attribution. On the 2024–2026 sample (`SPY` and large-cap US tech equities), the asymmetric regime-switching rule outperforms passive buy-and-hold in frictionless simulation (e.g., `SPY`: $+97.1\%$ vs. $+64.5\%$ benchmark, Sharpe $1.48$ vs. $1.07$).

**Important Methodological Caveats (Research Sandbox Scope):**
* **Frictionless Execution:** Simulated returns do not yet deduct bid–ask spreads, market impact, short-borrow fees, or margin financing costs during $-100\%$ tactical short intervals.
* **Constituent Selection & Survivorship Bias:** Single-stock tests on present-day S&P 500 mega-cap leaders (`NVDA`, `META`, `GOOGL`, etc.) reflect ex-post index winners and should be interpreted as stress-case illustrations rather than universe-wide out-of-sample alpha.
* **Threshold Calibration:** Regime cutoffs ($H_{\mathrm{VR}} < 0.45$, $\mathrm{SVJI} > 2.00$) are heuristic hyperparameters; rigorous nested walk-forward cross-validation and transaction-cost modeling are ongoing extensions.

---

## Quickstart & Local Installation

### 1. Clone & Set Up
```bash
git clone https://github.com/somabartha-cloud/I-modell.cc.git
cd I-modell.cc
python -m venv .venv
source .venv/bin/activate  # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Launch Unified Server
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
* Macroeconomic & Regime Sandbox: `http://127.0.0.1:8000`
* Hilbert–Gröbner Math Lab: `http://127.0.0.1:8000/math-lab`

### 3. Run Automated Test Suites (45 Unit & Integration Tests)
```bash
python -m unittest discover tests -v
python test_suite.py
```

---

## License
MIT License — Soma Bartha.
