# I-Engine: Macroeconomic Geometry & Decomposition

[![Firebase Hosting](https://img.shields.io/badge/Firebase-Hosting%20Live-orange?logo=firebase)](https://i-engine-c7609.web.app)
[![FastAPI](https://img.shields.io/badge/FastAPI-2.1.0-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg?logo=python)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-45%20passed-brightgreen.svg)](#-automated-test-suites)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An advanced macroeconomic simulation, forecasting, and quantitative investment platform built on **Algebraic Geometry (Gröbner Bases)**, **Morlet Wavelet Decomposition ($L^2$ Hilbert Space)**, **Maximum Entropy (MaxEnt) Adaptive Information Theory**, and **Asymmetric Variance-Ratio Hurst Memory Loss Shorting**.

Live Web Application: [https://i-engine-c7609.web.app](https://i-engine-c7609.web.app) (Mirror: [https://i-engine-macro.web.app](https://i-engine-macro.web.app))

---

## 🏛️ The 4 Core Architectural Pillars

```mermaid
flowchart TD
    A["Raw Financial & Energy Series (NG=F, BZ=F, SPY, Tech Basket)"] --> B["Regime Detector (Hurst H + Downside Jump Index SVJI)"]
    B -->|"H >= 0.50 & SVJI <= 1.35 (Peace Regime)"| C["1. Deterministic Gröbner Variety<br/>b_eff = b_base / (1 + λ ln(E/E0))"]
    B -->|"H < 0.45 or SVJI > 2.00 (Crisis Breakdown)"| D["2. Morlet Wavelet Shock Envelope & MaxEnt Adaptation<br/>E(t) = E0 + A exp(-Δt²/2σ²) cos(ω Δt)"]
    C --> E["3D Variety Surface V(I) ⊂ ℝ³"]
    D --> E
    E --> F["Macroeconomic Equilibrium Output Y*(t)"]
    F --> G["Quantitative Strategy Engine<br/>Macro Hedge (50% Com / 50% Cash) vs. Asymmetric Hurst Short (-100% Equity / Cash)"]
```

### 1. 3D Gröbner Variety Macroeconomic Equilibrium
Eliminates interest rate $r$ from the nonlinear IS-LM system using polynomial ideals in Lexicographic order $\mathrm{lex}(r > Y > E > G)$. The resulting elimination generator defines a deterministic 2D manifold $V(I) \subset \mathbb{R}^3$:
$$Y^* = \frac{h \cdot M + a \cdot G - a \cdot b_{\text{eff}} \cdot E}{h(1 - c) + a \cdot k}$$

### 2. MaxEnt Information Entropy & Morlet Wavelet Shock Envelope
During energy price cutoffs, structural energy dynamics are decomposed in $L^2$ Hilbert space:
$$E(t) = \max\left(E_{\text{floor}}, \, E_{\text{base}} + A \cdot e^{-\frac{(t - t_0)^2}{2\sigma^2}} \cdot \cos(\omega(t - t_0))\right)$$
Economic agents adapt to price volatility via maximum entropy relaxation:
$$b_{\text{eff}}(t) = \frac{b_{\text{base}}}{1 + \lambda \cdot \ln\left(\max\left(1, \, \frac{E(t)}{E_{\text{base}}}\right)\right)}$$

### 3. Real-Time Hurst Exponent ($H$) & Asymmetric Semivariance Jump Index ($\text{SVJI}$)
* **Hurst Exponent ($H$ / $H_{\mathrm{VR}}$):** Computed via Variance-Ratio memory estimation:
  $$H_{\mathrm{VR}}(t) = \frac{1}{2} \cdot \left(1 + \frac{\ln(\mathrm{VR}(k))}{\ln(k)}\right), \quad \mathrm{VR}(k) = \frac{\mathrm{Var}(r_{t}^{(k)})}{k \cdot \mathrm{Var}(r_{t}^{(1)})}$$
  $H_{\mathrm{VR}} \ge 0.50$ implies persistent trending memory; $H_{\mathrm{VR}} < 0.45$ signals critical regime breakdown.
* **Downside Semivariance Jump Index ($\text{SVJI}$):** Isolates strictly negative returns $\min(0, r_{\tau})$ to prevent false-alarm exits during massive positive earnings gaps (e.g. Meta +20%, Tesla +22%, Nvidia +16%).

### 4. Dynamic Regime-Switching & Cross-Sectional Dispersion Strategy
* **Macro Regimes (2011–2026 Primary 15Y):** 100% Equities (`SPY`) during peace; $50\%$ Energy Hedge (`NG=F` / `BZ=F`) $+$ $50\%$ T-Bills during crisis flags (+744.8% return, +92.0% Alpha vs. Buy & Hold).
* **Corporate & Tech Shocks (2024–2026):** Asymmetric Variance-Ratio Hurst Shorting switches to an aggressive $-100\%$ short stance when $H < 0.45$ with elevated downside semivariance, generating alpha during acute shocks while holding 5% p.a. T-Bill cash.

---

## 📊 S&P 500 & Top-8 Leaders Basket Empirical Backtest (2024–2026)

All quantitative evaluations are strictly executed using **lagged $t-1$ signals (zero lookahead bias)**:

| Constituent / Basket | Buy & Hold Return | Naive Symmetric | I-Engine Strategy Return | Net Alpha Spread | Strategy MDD | Benchmark MDD | Sharpe (Strat / BM) | Ending Wealth ($100k Seed) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **S&P 500 Dispersion Basket** | +137.09% | +94.12% | **+275.41%** | **+138.32%** | **-16.64%** | -29.64% | **1.93** / 1.18 | **$375,410** |
| **S&P 500 Top-8 Index (Equal-Weight)** | +117.97% | +117.42% | **+225.09%** | **+107.12%** | **-26.56%** | -30.67% | **1.51** / 1.02 | **$325,090** |
| **S&P 500 Index ETF (`SPY`)** | +64.46% | +43.53% | **+97.14%** | **+32.68%** | **-10.18%** | -18.76% | **1.48** / 1.07 | **$197,140** |
| **NVIDIA Corp. (`NVDA`)** | +272.01% | +271.34% | **+606.32%** | **+334.32%** | **-33.80%** | -36.88% | **1.64** / 1.16 | **$706,322** |
| **Meta Platforms Inc. (`META`)** | +86.99% | +93.14% | **+279.27%** | **+192.28%** | **-35.74%** | -34.15% | **1.34** / 0.70 | **$379,270** |
| **Alphabet Inc. (`GOOGL`)** | +110.53% | +81.31% | **+244.19%** | **+133.66%** | **-29.18%** | -30.62% | **1.48** / 0.93 | **$344,190** |
| **Tesla Inc. (`TSLA`)** | +52.18% | -11.55% | **+228.12%** | **+175.94%** | **-53.77%** | -53.77% | **0.97** / 0.51 | **$328,120** |
| **Broadcom Inc. (`AVGO`)** | +202.67% | +228.40% | **+219.35%** | **+16.69%** | **-40.56%** | -41.15% | **1.01** / 0.97 | **$319,353** |
| **Amazon.com Inc. (`AMZN`)** | +78.04% | +92.58% | **+189.29%** | **+111.25%** | **-18.72%** | -30.88% | **1.25** / 0.72 | **$289,290** |
| **Apple Inc. (`AAPL`)** | +91.21% | +18.60% | **+118.28%** | **+27.07%** | **-17.38%** | -33.36% | **1.07** / 0.90 | **$218,280** |
| **Microsoft Corp. (`MSFT`)** | +50.14% | +59.18% | **+92.78%** | **+42.64%** | **-31.94%** | -34.50% | **0.92** / 0.59 | **$192,780** |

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
# Full test suite (all 45 tests across quant, math lab, and main routes)
python -m unittest discover tests -v
python test_suite.py
```

---

## ☁️ Deployment

* **Firebase Hosting (Global CDN):**
  ```bash
  npx -y firebase-tools@latest deploy --only hosting
  ```
  Deploys static assets with zero-configuration SSL and client-side analytical simulation fallback.

---

## 🏛️ Hilbert-Gröbner Lab: Math & Operator Visualization Platform

An interactive educational & computational workbench unifying **Multivariate Algebraic Geometry (Gröbner Bases)**, **Function Hilbert Spaces ($L^2([a,b])$)**, and **Self-Adjoint Operator Spectral Theory**.

### 🌟 4 Interactive Workstations
1. **Gröbner Bases & 3D Varieties:** Step-by-step Buchberger algorithm animator, monomial orderings (`lex`, `grlex`, `grevlex`), elimination ideals, and real 3D algebraic variety ($V(I) \subset \mathbb{R}^3$) WebGL isosurfaces.
2. **$L^2$ Hilbert Space & Gram-Schmidt:** Step-by-step function orthogonalization, orthogonal projections (Legendre, Chebyshev, Fourier, Morlet wavelets), and Parseval energy convergence.
3. **Spectral Theory & Heisenberg Uncertainty:** 1D Schrödinger Hamiltonian eigensolver for harmonic, double-well, and lattice potentials, paired with position-momentum wavepacket evolution and live Heisenberg uncertainty gauge ($\Delta x \cdot \Delta p \ge \hbar / 2$).
4. **The Algebraic-Hilbert Bridge:** Finite-dimensional Hilbert space on quotient ring $\mathbb{C}[x]/I$ with discrete trace inner products, Gram matrix heatmaps, multiplication operators $M_y$, and variety root recovery via Stickelberger's Theorem.

Access via the unified server at **[http://127.0.0.1:8000/math-lab](http://127.0.0.1:8000/math-lab)** or live at **[https://i-engine-c7609.web.app/math-lab](https://i-engine-c7609.web.app/math-lab)**.

---

## 📄 License
MIT License. Created by Soma Bartha.
