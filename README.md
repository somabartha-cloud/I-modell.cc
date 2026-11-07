# I-Engine: Macroeconomic Geometry & Decomposition

[![Firebase Hosting](https://img.shields.io/badge/Firebase-Hosting%20Live-orange?logo=firebase)](https://i-engine-c7609.web.app)
[![FastAPI](https://img.shields.io/badge/FastAPI-2.1.0-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg?logo=python)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An advanced macroeconomic simulation, forecasting, and quantitative investment platform built on **Algebraic Geometry (Gröbner Bases)**, **Morlet Wavelet Decomposition ($L^2$ Hilbert Space)**, and **Maximum Entropy (MaxEnt) Adaptive Information Theory**.

Live Web Application: [https://i-engine-c7609.web.app](https://i-engine-c7609.web.app) (Mirror: [https://i-engine-macro.web.app](https://i-engine-macro.web.app))

---

## 🏛️ The 4 Core Architectural Pillars

```mermaid
flowchart TD
    A["Raw Financial & Energy Series (NG=F, BZ=F, SPY)"] --> B["Regime Detector (Hurst H + Volatility Jump VJI)"]
    B -->|"H >= 0.50 & VJI <= 1.75 (Quiet Market)"| C["1. Deterministic Gröbner Variety<br/>b_eff = b_base / (1 + λ ln(E/E0))"]
    B -->|"H < 0.50 or VJI > 1.75 (Panic Shock)"| D["2. Morlet Wavelet Envelope & MaxEnt Adaptation<br/>E(t) = E0 + A exp(-Δt²/2σ²) cos(ω Δt)"]
    C --> E["3D Variety Surface V(I) ⊂ ℝ³"]
    D --> E
    E --> F["Macroeconomic Equilibrium Output Y*(t)"]
    F --> G["Quantitative Strategy Engine<br/>100% SPY (Peace) vs. 50% Energy + 50% T-Bills (Crisis)"]
```

### 1. 3D Gröbner Variety Macroeconomic Equilibrium
Eliminates interest rate $r$ from the nonlinear IS-LM system using polynomial ideals in Lexicographic order $\mathrm{lex}(r > Y > E > G)$. The resulting elimination generator defines a deterministic 2D manifold $V(I) \subset \mathbb{R}^3$:
$$Y^* = \frac{h \cdot M + a \cdot G - a \cdot b_{\text{eff}} \cdot E}{h(1 - c) + a \cdot k}$$

### 2. MaxEnt Information Entropy & Morlet Wavelet Shock Envelope
During energy price cutoffs, structural energy dynamics are decomposed in $L^2$ Hilbert space:
$$E(t) = \max\left(E_{\text{floor}}, \, E_{\text{base}} + A \cdot e^{-\frac{(t - t_0)^2}{2\sigma^2}} \cdot \cos(\omega(t - t_0))\right)$$
Economic agents adapt to price volatility via maximum entropy relaxation:
$$b_{\text{eff}}(t) = \frac{b_{\text{base}}}{1 + \lambda \cdot \ln\left(\max\left(1, \, \frac{E(t)}{E_{\text{base}}}\right)\right)}$$

### 3. Real-Time Hurst Exponent ($H$) & Volatility Jump Index ($\text{VJI}$)
* **Hurst Exponent ($H$):** Detects regime memory via rescaled range regression $\mathbb{E}[R(n)/S(n)] \propto c \cdot n^H$. $H \ge 0.50$ indicates trending persistence, while $H < 0.50$ signals mean-reverting turbulence.
* **Volatility Jump Index ($\text{VJI}$):** Ratio of short-term (14-day) to baseline (60-day) realized volatility $\text{VJI} = \sigma_{14} / \sigma_{60}$. Spikes $> 1.75\text{x}$ trigger defensive reallocation with zero lag compared to traditional moving averages.

### 4. Dynamic Regime-Switching Strategy
* **Peace Stance ($H \ge 0.50$ & $\text{VJI} \le 1.75$):** $100\%$ Equities (`SPY` or `QQQ`).
* **Crisis Shelter ($H < 0.50$ or $\text{VJI} > 1.75$):** $50\%$ Energy Hedge (`NG=F` / `BZ=F`) $+$ $50\%$ T-Bills (Cash Yield).
* **Backtest Results (2011–2026):** **+744.8%** return (+92.0% Alpha vs. Buy & Hold benchmark) with 33% lower maximum drawdown.

---

## 🚀 Quickstart & Local Installation

### Prerequisites
* Python 3.10+
* Virtual environment tool (`venv` or `uv`)

### 1. Clone & Set Up
```bash
git clone https://github.com/somabartha-cloud/I-engine.git
cd I-engine
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Launch Local Server
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

---

## 🧪 Automated Test Suites

```bash
# Unit & integration tests
python -m unittest test_suite.py

# End-to-end multi-agent simulation test
python agent_simulation_test.py
```

---

## ☁️ Deployment

* **Firebase Hosting (Global CDN):**
  ```bash
  npx -y firebase-tools@latest deploy --only hosting
  ```
  Deploys static assets with zero-configuration SSL and client-side analytical simulation fallback.

---

## 📄 License
MIT License. Created by Soma Bartha.


---

## 🏛️ Hilbert-Gröbner Lab: Math & Operator Visualization Platform

An interactive educational & computational workbench unifying **Multivariate Algebraic Geometry (Gröbner Bases)**, **Function Hilbert Spaces ($L^2([a,b])$)**, and **Self-Adjoint Operator Spectral Theory**.

### 🌟 4 Interactive Workstations
1. **Gröbner Bases & 3D Varieties:** Step-by-step Buchberger algorithm animator, monomial orderings (`lex`, `grlex`, `grevlex`), elimination ideals, and real 3D algebraic variety ($V(I) \subset \mathbb{R}^3$) WebGL isosurfaces.
2. **$L^2$ Hilbert Space & Gram-Schmidt:** Step-by-step function orthogonalization, orthogonal projections (Legendre, Chebyshev, Fourier, Morlet wavelets), and Parseval energy convergence.
3. **Spectral Theory & Heisenberg Uncertainty:** 1D Schrödinger Hamiltonian eigensolver for harmonic, double-well, and lattice potentials, paired with position-momentum wavepacket evolution and live Heisenberg uncertainty gauge ($\Delta x \cdot \Delta p \ge \hbar / 2$).
4. **The Algebraic-Hilbert Bridge:** Finite-dimensional Hilbert space on quotient ring $\mathbb{C}[x]/I$ with discrete trace inner products, Gram matrix heatmaps, multiplication operators $M_y$, and variety root recovery via Stickelberger's Theorem.

### 🚀 Launching the Math Lab
```bash
python run_math_lab.py
```
Open **[http://127.0.0.1:8050](http://127.0.0.1:8050)** in your browser.

Or access via the unified server at **[http://127.0.0.1:8000/math-lab](http://127.0.0.1:8000/math-lab)**.
