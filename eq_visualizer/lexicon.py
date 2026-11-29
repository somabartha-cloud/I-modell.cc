"""
Lexicon & Interactive Explanation Engine for Equation Systems.

Provides:
1. Pre-integrated guesses for mathematical, geometric, macroeconomic, physical,
   and engineering symbols, with automatic context disambiguation (e.g., 'r' as
   radial distance in geometry vs. real interest rate in macroeconomics).
2. Role classification guesses ('variable' in lex ordering vs. 'parameter' slider).
3. On-demand explanation of ANY symbol, equation, lex generator, elimination ideal,
   partial derivative, or mathematical concept, weaving user-confirmed symbol
   meanings directly into rigorous mathematical prose.
"""

from __future__ import annotations

import re
from typing import Any

import sympy as sp


# --------------------------------------------------------------------------- #
# Pre-Integrated Multi-Domain Symbol Knowledge Base
# --------------------------------------------------------------------------- #
# Each entry maps base symbol -> {
#   "role": "variable" | "parameter",
#   "default_value": float (used if role == "parameter" or sliced),
#   "domains": { domain_name: meaning_str, ... },
#   "fallback": meaning_str,
#   "alternatives": [meaning_str, ...]
# }
SYMBOL_KNOWLEDGE: dict[str, dict[str, Any]] = {
    # Spatial / Algebraic Coordinates
    "x": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "geometry": "Primary horizontal coordinate (1st spatial axis)",
            "economics": "Primary endogenous state quantity / allocation",
            "physics": "Horizontal position / displacement coordinate",
        },
        "fallback": "1st unknown variable / primary coordinate axis",
        "alternatives": [
            "Primary horizontal coordinate (1st spatial axis)",
            "1st unknown state variable",
            "Input quantity / horizontal displacement",
        ],
    },
    "y": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "geometry": "Secondary depth/vertical coordinate (2nd spatial axis)",
            "economics": "Secondary endogenous state / output quantity",
            "physics": "Lateral or vertical position coordinate",
        },
        "fallback": "2nd unknown variable / secondary coordinate axis",
        "alternatives": [
            "Secondary coordinate (2nd spatial axis)",
            "Dependent response variable",
            "2nd unknown state variable",
        ],
    },
    "z": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "geometry": "Vertical height / elevation coordinate (3rd spatial axis)",
            "economics": "Tertiary endogenous state / surface height",
            "physics": "Vertical altitude / potential height coordinate",
        },
        "fallback": "3rd unknown variable / vertical surface axis",
        "alternatives": [
            "Vertical height coordinate (3rd spatial axis)",
            "Surface elevation / objective level",
            "3rd unknown state variable",
        ],
    },
    "w": {
        "role": "variable",
        "default_value": 0.0,
        "domains": {
            "geometry": "4th-dimensional hyper-coordinate (cross-section slice variable)",
            "economics": "Real wage rate / factor price",
            "physics": "Angular velocity or work state variable",
        },
        "fallback": "4th coordinate / auxiliary state variable",
        "alternatives": [
            "4th-dimensional hyper-coordinate",
            "Real wage rate",
            "Auxiliary weight / state variable",
        ],
    },
    "u": {
        "role": "variable",
        "default_value": 0.5,
        "domains": {
            "geometry": "1st intrinsic surface parameter / auxiliary coordinate",
            "economics": "Unemployment rate or utility level",
            "physics": "Internal energy density / flow velocity x-component",
        },
        "fallback": "Auxiliary state variable / intrinsic coordinate u",
        "alternatives": [
            "Intrinsic surface coordinate u",
            "Control input / utility level",
            "Velocity component u",
        ],
    },
    "v": {
        "role": "variable",
        "default_value": 0.5,
        "domains": {
            "geometry": "2nd intrinsic surface parameter / auxiliary coordinate",
            "physics": "Velocity / speed of motion",
            "economics": "Valuation or vacancy rate",
        },
        "fallback": "Velocity or 2nd auxiliary state variable v",
        "alternatives": [
            "Velocity / speed",
            "Intrinsic surface coordinate v",
            "Valuation state variable",
        ],
    },
    "t": {
        "role": "variable",
        "default_value": 0.0,
        "domains": {
            "physics": "Time coordinate / evolution parameter",
            "economics": "Time period / tax rate",
            "geometry": "Curve parameter along trajectory",
        },
        "fallback": "Time variable / trajectory parameter",
        "alternatives": [
            "Time coordinate / evolution step",
            "Curve parameter t",
            "Proportional tax rate",
        ],
    },

    # Macroeconomics & Finance (matching I-Engine conventions)
    "r": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "economics": "Real interest rate (borrowing cost / money-market yield)",
            "geometry": "Radial distance from origin",
            "physics": "Radial separation distance",
        },
        "fallback": "Real interest rate or radial distance",
        "alternatives": [
            "Real interest rate (borrowing cost)",
            "Radial distance from origin",
            "Intrinsic growth rate",
        ],
    },
    "Y": {
        "role": "variable",
        "default_value": 100.0,
        "domains": {
            "economics": "Aggregate economic output (Real GDP / equilibrium income)",
            "geometry": "Uppercase vertical / macro coordinate Y",
            "physics": "Young's modulus / admittance",
        },
        "fallback": "Aggregate economic output (Real GDP) / system output",
        "alternatives": [
            "Aggregate economic output (Real GDP)",
            "System output / yield Y",
            "Vertical coordinate Y",
        ],
    },
    "E": {
        "role": "variable",
        "default_value": 20.0,
        "domains": {
            "economics": "Energy price index (oil / natural gas input cost)",
            "physics": "Total mechanical / electromagnetic energy",
            "geometry": "First fundamental form coefficient / parameter E",
        },
        "fallback": "Energy price index or total system energy",
        "alternatives": [
            "Energy price index (exogenous input cost)",
            "Total energy of the system",
            "Electric field strength",
        ],
    },
    "G": {
        "role": "variable",
        "default_value": 17.0,
        "domains": {
            "economics": "Government fiscal expenditure (public spending policy)",
            "physics": "Gibbs free energy / gravitational constant",
            "geometry": "Metric coefficient / generator G",
        },
        "fallback": "Government fiscal expenditure or system gain",
        "alternatives": [
            "Government fiscal expenditure (public spending)",
            "Gibbs free energy",
            "Universal gravitational constant",
        ],
    },
    "M": {
        "role": "parameter",
        "default_value": 100.0,
        "domains": {
            "economics": "Real money supply (central bank liquidity)",
            "physics": "Total mass / magnetization",
            "geometry": "Manifold bound / scale constant M",
        },
        "fallback": "Real money supply or total mass constant",
        "alternatives": [
            "Real money supply (central bank liquidity)",
            "Total mass M",
            "Bending moment / upper bound",
        ],
    },
    "C": {
        "role": "variable",
        "default_value": 50.0,
        "domains": {
            "economics": "Aggregate private consumption",
            "physics": "Heat capacity / electrical capacitance",
            "geometry": "Integration / curvature constant C",
        },
        "fallback": "Consumption level or capacitance / constant C",
        "alternatives": [
            "Aggregate private consumption",
            "Integration constant C",
            "Electrical capacitance / heat capacity",
        ],
    },
    "I": {
        "role": "variable",
        "default_value": 20.0,
        "domains": {
            "economics": "Private capital investment",
            "physics": "Electric current or moment of inertia",
            "geometry": "Invariant / indicator value I",
        },
        "fallback": "Private investment or electric current / inertia",
        "alternatives": [
            "Private capital investment",
            "Electric current",
            "Moment of inertia",
        ],
    },
    "K": {
        "role": "variable",
        "default_value": 10.0,
        "domains": {
            "economics": "Physical capital stock",
            "physics": "Kinetic energy / spring stiffness",
            "geometry": "Gaussian curvature K",
        },
        "fallback": "Capital stock, kinetic energy, or curvature K",
        "alternatives": [
            "Physical capital stock",
            "Kinetic energy",
            "Gaussian curvature / equilibrium constant",
        ],
    },
    "L": {
        "role": "variable",
        "default_value": 10.0,
        "domains": {
            "economics": "Labor supply / liquidity demand",
            "physics": "Lagrangian / angular momentum / characteristic length",
            "geometry": "Arc length / linear scale L",
        },
        "fallback": "Labor input, Lagrangian, or characteristic length L",
        "alternatives": [
            "Labor input / employment",
            "Lagrangian / angular momentum",
            "Characteristic length L",
        ],
    },
    "P": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "physics": "Pressure",
            "economics": "Aggregate price level / market price",
            "geometry": "Projection coordinate / power P",
        },
        "fallback": "Market price level or physical pressure",
        "alternatives": [
            "Aggregate price level / asset price",
            "Fluid / gas pressure",
            "Power output",
        ],
    },
    "Q": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "economics": "Quantity demanded / supplied (output volume)",
            "physics": "Heat transfer or electric charge",
            "geometry": "Quadratic form value Q",
        },
        "fallback": "Output quantity, heat transfer, or electric charge",
        "alternatives": [
            "Market quantity demanded / supplied",
            "Thermal heat / electric charge",
            "Volumetric flow rate",
        ],
    },
    "V": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "physics": "Volume or potential energy / voltage",
            "economics": "Velocity of money / portfolio value",
            "geometry": "Enclosed 3D volume",
        },
        "fallback": "Volume, potential energy, or value function V",
        "alternatives": [
            "3D volume",
            "Potential energy / voltage",
            "Portfolio / firm value",
        ],
    },
    "T": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "physics": "Absolute temperature or oscillation period",
            "economics": "Net taxes / time horizon",
            "geometry": "Tension / transformation parameter T",
        },
        "fallback": "Absolute temperature, net taxes, or period T",
        "alternatives": [
            "Absolute temperature",
            "Net government taxes",
            "Oscillation period / tension",
        ],
    },
    "F": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "physics": "Net applied force / Helmholtz free energy",
            "economics": "Fixed cost / financial flow",
            "geometry": "Implicit surface value F",
        },
        "fallback": "Applied force, free energy, or fixed cost F",
        "alternatives": [
            "Net applied force",
            "Fixed production cost",
            "Helmholtz free energy",
        ],
    },
    "S": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "economics": "Aggregate savings / spot asset price",
            "physics": "Thermodynamic / information entropy",
            "geometry": "Surface area S",
        },
        "fallback": "Aggregate savings, entropy, or surface area S",
        "alternatives": [
            "Aggregate national savings / spot price",
            "Information / thermodynamic entropy",
            "Surface area",
        ],
    },
    "R": {
        "role": "parameter",
        "default_value": 2.0,
        "domains": {
            "geometry": "Circle / sphere / torus major radius",
            "physics": "Universal gas constant / electrical resistance",
            "economics": "Gross return / reserve requirement",
        },
        "fallback": "Geometric radius R or universal gas / resistance constant",
        "alternatives": [
            "Geometric radius R",
            "Universal gas constant / resistance",
            "Gross return rate",
        ],
    },
    "A": {
        "role": "parameter",
        "default_value": 1.5,
        "domains": {
            "physics": "Wave / shock amplitude",
            "economics": "Total factor productivity (TFP) / shock amplitude",
            "geometry": "Cross-sectional area / scale coefficient A",
        },
        "fallback": "Shock / wave amplitude or productivity scale A",
        "alternatives": [
            "Wave / shock amplitude A",
            "Total factor productivity (TFP)",
            "Area / leading scale factor",
        ],
    },

    # Classic Lowercase Structural Coefficients & Parameters
    "a": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {
            "economics": "Interest sensitivity of investment / autonomous intercept",
            "physics": "Linear acceleration or lattice / semi-major axis constant",
            "geometry": "Semi-major axis / 1st structural coefficient a",
        },
        "fallback": "Structural scale parameter / semi-axis a",
        "alternatives": [
            "Semi-major axis / geometric coefficient a",
            "Interest sensitivity of investment",
            "Linear acceleration",
        ],
    },
    "b": {
        "role": "parameter",
        "default_value": 1.2,
        "domains": {
            "economics": "Energy-cost transmission / slope coefficient",
            "geometry": "Semi-minor axis / y-intercept parameter b",
            "physics": "Viscous damping coefficient",
        },
        "fallback": "Slope / transmission coefficient or semi-axis b",
        "alternatives": [
            "Intercept / semi-minor axis b",
            "Energy-cost transmission coefficient",
            "Damping coefficient",
        ],
    },
    "c": {
        "role": "parameter",
        "default_value": 0.6,
        "domains": {
            "economics": "Marginal propensity to consume (0 < c < 1)",
            "physics": "Wave propagation speed / speed of light",
            "geometry": "Vertical semi-axis / constant offset c",
        },
        "fallback": "Constant offset, wave speed, or propensity to consume c",
        "alternatives": [
            "Constant offset / 3rd semi-axis c",
            "Marginal propensity to consume",
            "Wave propagation speed",
        ],
    },
    "d": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {
            "geometry": "Plane offset / Euclidean distance d",
            "physics": "Separation thickness / damping parameter",
            "economics": "Depreciation / sensitivity parameter d",
        },
        "fallback": "Distance / plane offset parameter d",
        "alternatives": [
            "Plane offset / distance d",
            "Depreciation rate",
            "Thickness / damping parameter",
        ],
    },
    "h": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {
            "economics": "Interest sensitivity of money demand",
            "physics": "Step size / Planck constant / fluid depth",
            "geometry": "Altitude / step offset h",
        },
        "fallback": "Sensitivity coefficient, step size, or height parameter h",
        "alternatives": [
            "Interest sensitivity of money demand",
            "Height / step parameter h",
            "Planck scale / film thickness",
        ],
    },
    "k": {
        "role": "parameter",
        "default_value": 0.5,
        "domains": {
            "economics": "Income sensitivity of money demand",
            "physics": "Spring stiffness / wave number / Boltzmann constant",
            "geometry": "Curvature / scaling parameter k",
        },
        "fallback": "Coupling / stiffness / sensitivity constant k",
        "alternatives": [
            "Spring stiffness / wave number k",
            "Income sensitivity of money demand",
            "Proportionality constant k",
        ],
    },
    "m": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {
            "physics": "Particle / body mass",
            "geometry": "Line slope m",
            "economics": "Import propensity / money multiplier m",
        },
        "fallback": "Line slope m or physical mass",
        "alternatives": [
            "Line slope m",
            "Physical mass m",
            "Money / import multiplier",
        ],
    },
    "n": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {
            "physics": "Molar amount of substance / refractive index",
            "geometry": "Normal / degree exponent parameter n",
            "economics": "Population / labor growth rate n",
        },
        "fallback": "Count / exponent / molar parameter n",
        "alternatives": [
            "Refractive index / molar quantity n",
            "Order / degree parameter n",
            "Growth rate n",
        ],
    },
    "p": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "physics": "Canonical momentum",
            "economics": "Unit price / probability p",
            "geometry": "Focal parameter p",
        },
        "fallback": "Momentum, unit price, or focal parameter p",
        "alternatives": [
            "Canonical momentum p",
            "Unit price / probability p",
            "Parabola focal parameter p",
        ],
    },
    "q": {
        "role": "variable",
        "default_value": 1.0,
        "domains": {
            "physics": "Generalized position coordinate / charge q",
            "economics": "Individual firm output / Tobin's q",
            "geometry": "Secondary parameter q",
        },
        "fallback": "Generalized coordinate, charge, or firm output q",
        "alternatives": [
            "Generalized position coordinate q",
            "Individual output quantity q",
            "Electric charge q",
        ],
    },

    # Greek Letters
    "alpha": {
        "role": "parameter",
        "default_value": 0.5,
        "domains": {},
        "fallback": "Primary elasticity / angular / coupling parameter α",
        "alternatives": [
            "Capital output elasticity / intercept α",
            "Angle / inclination α",
            "Growth / attenuation rate α",
        ],
    },
    "beta": {
        "role": "parameter",
        "default_value": 0.5,
        "domains": {},
        "fallback": "Sensitivity / discount / slope coefficient β",
        "alternatives": [
            "Slope / sensitivity exposure β",
            "Discount factor β",
            "Secondary angle / coupling β",
        ],
    },
    "gamma": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {},
        "fallback": "Adiabatic / risk-aversion / damping exponent γ",
        "alternatives": [
            "Damping / Coupling rate γ",
            "Adiabatic index / Lorentz factor γ",
            "Risk-aversion coefficient γ",
        ],
    },
    "delta": {
        "role": "parameter",
        "default_value": 0.1,
        "domains": {},
        "fallback": "Depreciation rate / perturbation increment δ",
        "alternatives": [
            "Capital depreciation rate δ",
            "Small perturbation / offset δ",
            "Phase shift δ",
        ],
    },
    "epsilon": {
        "role": "parameter",
        "default_value": 0.1,
        "domains": {},
        "fallback": "Perturbation scale / eccentricity / permittivity ε",
        "alternatives": [
            "Small perturbation parameter ε",
            "Conic eccentricity ε",
            "Demand elasticity ε",
        ],
    },
    "lambda": {
        "role": "parameter",
        "default_value": 0.35,
        "domains": {
            "economics": "MaxEnt adaptation elasticity / Lagrange shadow multiplier λ",
            "physics": "Wavelength / decay constant λ",
            "geometry": "Eigenvalue / homothety ratio λ",
        },
        "fallback": "Adaptation elasticity, Lagrange multiplier, or eigenvalue λ",
        "alternatives": [
            "MaxEnt adaptation elasticity λ",
            "Lagrange multiplier (shadow price) λ",
            "Eigenvalue / wavelength λ",
        ],
    },
    "mu": {
        "role": "parameter",
        "default_value": 0.5,
        "domains": {},
        "fallback": "Drift / mean / chemical potential / friction coefficient μ",
        "alternatives": [
            "Mean / drift rate μ",
            "Friction / viscosity coefficient μ",
            "Markup / chemical potential μ",
        ],
    },
    "rho": {
        "role": "parameter",
        "default_value": 0.5,
        "domains": {},
        "fallback": "Density, correlation, or time-preference rate ρ",
        "alternatives": [
            "Mass / charge density ρ",
            "Correlation / persistence coefficient ρ",
            "Spherical radial coordinate ρ",
        ],
    },
    "sigma": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {
            "economics": "Volatility / shock duration width / substitution elasticity σ",
            "physics": "Gaussian width / stress / conductivity σ",
        },
        "fallback": "Volatility, Gaussian shock width, or standard deviation σ",
        "alternatives": [
            "Volatility / Gaussian envelope width σ",
            "Elasticity of substitution σ",
            "Mechanical stress / surface tension σ",
        ],
    },
    "omega": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {},
        "fallback": "Angular carrier frequency ω (radians per unit)",
        "alternatives": [
            "Angular oscillation frequency ω",
            "Portfolio / convex weight ω",
            "Vorticity ω",
        ],
    },
    "theta": {
        "role": "parameter",
        "default_value": 0.785,
        "domains": {},
        "fallback": "Polar / rotation angle or structural parameter θ",
        "alternatives": [
            "Rotation / polar angle θ",
            "Mean-reversion speed θ",
            "Governance / share parameter θ",
        ],
    },
    "phi": {
        "role": "parameter",
        "default_value": 0.5,
        "domains": {},
        "fallback": "Azimuthal phase angle or potential field φ",
        "alternatives": [
            "Phase / azimuthal angle φ",
            "Scalar potential φ",
            "Taylor-rule policy response φ",
        ],
    },
    "kappa": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {},
        "fallback": "Curvature / transmission / mean-reversion rate κ",
        "alternatives": [
            "Transmission / Phillips-curve slope κ",
            "Geometric curvature κ",
            "Thermal conductivity κ",
        ],
    },
    "tau": {
        "role": "parameter",
        "default_value": 1.0,
        "domains": {},
        "fallback": "Relaxation time constant, torque, or tax rate τ",
        "alternatives": [
            "Characteristic relaxation time τ",
            "Marginal tax / tariff rate τ",
            "Mechanical torque / shear stress τ",
        ],
    },
}

GREEK_NAMES = {
    "alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta",
    "iota", "kappa", "lambda", "mu", "nu", "xi", "pi", "rho", "sigma",
    "tau", "upsilon", "phi", "chi", "psi", "omega",
    "Delta", "Gamma", "Lambda", "Omega", "Phi", "Psi", "Sigma", "Theta",
}

SUBSCRIPT_HINTS = {
    "0": "baseline / initial value",
    "base": "baseline steady-state value",
    "eff": "effective / adaptive value",
    "min": "lower bound / minimum",
    "max": "upper bound / maximum",
    "eq": "equilibrium value",
    "star": "optimal / equilibrium value",
}


def detect_domain_context(symbol_names: list[str]) -> str:
    """
    Heuristically infer the dominant application domain from the symbol set so
    ambiguous symbols (like 'r', 'E', 'G', 'P', 'V') get the smartest default guess.
    """
    s_set = set(symbol_names)
    econ_hits = len(s_set & {"Y", "G", "M", "C", "I", "K", "L", "b_eff", "E_0"})
    if ("Y" in s_set and ("r" in s_set or "G" in s_set or "E" in s_set)) or econ_hits >= 2:
        return "economics"
    phys_hits = len(s_set & {"P", "V", "T", "F", "m", "v", "omega", "p", "q"})
    if ({"P", "V"} <= s_set) or ({"F", "m"} <= s_set) or phys_hits >= 3:
        return "physics"
    return "geometry"


def symbol_to_latex(sym_name: str) -> str:
    """Render a symbol string cleanly into LaTeX (handling Greek letters & subscripts)."""
    if "_" in sym_name:
        base, sub = sym_name.split("_", 1)
        base_ltx = f"\\{base}" if base in GREEK_NAMES else base
        sub_ltx = f"\\text{{{sub}}}" if len(sub) > 1 and sub not in GREEK_NAMES else (
            f"\\{sub}" if sub in GREEK_NAMES else sub
        )
        return f"{base_ltx}_{{{sub_ltx}}}"
    if sym_name in GREEK_NAMES:
        return f"\\{sym_name}"
    return sym_name


def guess_symbol_metadata(
    sym_name: str,
    all_symbols: list[str],
    context_domain: str | None = None,
) -> dict[str, Any]:
    """
    Return a rich pre-integrated guess for `sym_name`:
    {name, latex, role, default_value, guessed_meaning, alternatives, domain_detected}
    """
    domain = context_domain or detect_domain_context(all_symbols)
    base = sym_name
    sub = None
    if "_" in sym_name:
        base, sub = sym_name.split("_", 1)

    entry = SYMBOL_KNOWLEDGE.get(sym_name) or SYMBOL_KNOWLEDGE.get(base)

    if entry:
        meaning = entry.get("domains", {}).get(domain) or entry["fallback"]
        role = entry["role"]
        default_val = float(entry["default_value"])
        alternatives = list(entry.get("alternatives", []))
    else:
        # Fallback heuristics for arbitrary user identifiers (e.g. price, temp, x1, k2)
        lower = sym_name.lower()
        if re.match(r"^[xyzuvw]\d*$", lower):
            meaning = f"Coordinate / unknown variable {sym_name}"
            role = "variable"
            default_val = 1.0
            alternatives = [f"Coordinate axis {sym_name}", f"Endogenous state variable {sym_name}"]
        elif base in GREEK_NAMES or re.match(r"^[abcdhkmnp]\d*$", lower):
            meaning = f"Structural parameter / coefficient {sym_name}"
            role = "parameter"
            default_val = 1.0
            alternatives = [f"Tunable parameter {sym_name}", f"Unknown variable {sym_name}"]
        else:
            meaning = f"System quantity '{sym_name}'"
            role = "variable" if len(all_symbols) <= 4 else "parameter"
            default_val = 1.0
            alternatives = [
                f"Endogenous system variable {sym_name}",
                f"Exogenous parameter / constant {sym_name}",
            ]

    # Refine if subscripted (e.g. E_0, x_0, b_base -> usually parameter!)
    if sub is not None:
        sub_desc = SUBSCRIPT_HINTS.get(sub.lower(), f"indexed by '{sub}'")
        meaning = f"{meaning} ({sub_desc})"
        if sub.lower() in {"0", "base", "min", "max", "init", "ref"}:
            role = "parameter"
        if meaning not in alternatives:
            alternatives.insert(0, meaning)

    if meaning not in alternatives:
        alternatives.insert(0, meaning)

    return {
        "name": sym_name,
        "latex": symbol_to_latex(sym_name),
        "role": role,
        "value": default_val,
        "meaning": meaning,
        "guessed_meaning": meaning,
        "alternatives": alternatives[:4],
        "domain_context": domain,
    }


def normalize_symbol_roles(guesses: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Ensure a mathematically sensible split on initial guess:
    - At least 1 symbol must be a 'variable' (cannot have 0 variables!).
    - If <= 3 total symbols and all look like coordinates/unknowns, keep them as variables.
    """
    if not guesses:
        return guesses
    has_var = any(g["role"] == "variable" for g in guesses)
    if not has_var:
        # Promote up to the first 3 symbols to variables
        for g in guesses[: min(3, len(guesses))]:
            g["role"] = "variable"
    return guesses


# --------------------------------------------------------------------------- #
# Mathematical Concept Encyclopedia (Contextualized to Active System)
# --------------------------------------------------------------------------- #
CONCEPT_KEYS: dict[str, tuple[str, list[str]]] = {
    "lex": ("Lexicographic Monomial Ordering (lex)", ["lex", "lexicographic", "lexiograf", "lexikografikus", "order", "ordering"]),
    "groebner": ("Reduced Gröbner Basis", ["groebner", "grobner", "gröbner", "buchberger", "basis"]),
    "elimination": ("Elimination Ideal & Projection", ["elimination", "eliminate", "projection", "shadow", "i_1", "i_2", "triangular"]),
    "variety": ("Real vs. Complex Algebraic Variety V(I)", ["variety", "locus", "zero locus", "v(i)", "manifold", "surface"]),
    "quotient": ("Quotient Ring K[x]/I & Multiplicity", ["quotient", "macaulay", "multiplicity", "krull", "dimension", "dim"]),
    "guard": ("Rational Denominator Clearing & Domain Guards (Q ≠ 0)", ["guard", "denominator", "rational", "fraction", "spurious", "hole"]),
    "jacobian": ("Jacobian Matrix, Smoothness & Singularities", ["jacobian", "singular", "singularity", "smooth", "tangent", "rank"]),
    "geogebra": ("GeoGebra 3D Coordinate & Parameter Mapping", ["geogebra", "3d", "axes", "viewport", "canvas"]),
}


def build_interactive_explanation(
    query: str,
    analysis: dict[str, Any],
    symbols_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Explain ANY symbol, equation, lex basis generator, elimination step,
    sensitivity derivative (e.g. 'dY/dE'), or mathematical concept asked by the user,
    combining rigorous mathematics with the user's confirmed symbol meanings.
    """
    q = query.strip()
    if not q:
        return {
            "title": "Ask About Any Element",
            "category": "Prompt",
            "latex": "",
            "domain_meaning": "Select or type any symbol (e.g. x, r, Y), equation (f1, g1), sensitivity (dY/dE), or concept (lex, Gröbner, elimination, singularity).",
            "mathematical_meaning": "Every object in the equation system, lexicographic chain, and 3D viewport can be inspected here.",
            "details": [],
        }

    vars_ordered: list[str] = analysis.get("lex_description", {}).get("ordered_variables", [])
    params_list: list[str] = [
        s["name"] for s in symbols_map.values() if s.get("role") == "parameter"
    ]

    # ------------------------------------------------------------------
    # 1. Exact Symbol Match (e.g. "x", "r", "Y", "lambda")
    # ------------------------------------------------------------------
    clean_sym = q.lstrip("\\")
    if clean_sym in symbols_map:
        meta = symbols_map[clean_sym]
        role = meta.get("role", "variable")
        meaning = meta.get("meaning") or meta.get("guessed_meaning") or clean_sym
        ltx = meta.get("latex") or symbol_to_latex(clean_sym)

        appearing_eqs = []
        for idx, peq in enumerate(analysis.get("parsed_equations", []), start=1):
            if clean_sym in peq.get("symbols", []):
                appearing_eqs.append(f"\\(f_{{{idx}}}: {peq['latex']}\\)")

        details: list[str] = []
        ord_ltx = analysis.get("lex_description", {}).get("ordering_latex", "\\operatorname{lex}")
        if role == "variable":
            pos = vars_ordered.index(clean_sym) + 1 if clean_sym in vars_ordered else 1
            total_v = len(vars_ordered)
            axes_map = analysis.get("visualization", {}).get("geogebra", {}).get("axes_mapping", {})
            inv_axes = {v: k.upper() for k, v in axes_map.items() if v}

            rem_ltx = ", ".join(symbol_to_latex(v) for v in vars_ordered[1:])
            if pos == 1 and total_v > 1 and len(analysis.get("parsed_equations", [])) >= 2:
                lex_role_desc = (
                    f"Ranked #{pos} of {total_v} in \\({ord_ltx}\\): "
                    f"Buchberger's algorithm eliminates \\({ltx}\\) first so downstream equations depend only on \\(({rem_ltx})\\)."
                )
            else:
                lex_role_desc = (
                    f"Ranked #{pos} of {total_v} in \\({ord_ltx}\\)."
                )

            if clean_sym in inv_axes:
                lex_role_desc += f" Mapped directly to the {inv_axes[clean_sym]}-axis in GeoGebra 3D and Plotly."
            else:
                lex_role_desc += " Eliminated algebraically (or held at its slice value) prior to 3D projection."
        else:
            val = meta.get("value", 1.0)
            lex_role_desc = (
                f"Treated as an exogenous tunable parameter (current value \\({ltx} = {val:g}\\)). "
                f"Adjusting its slider continuously deforms the variety \\(V(I)\\) in 3D."
            )

        # Check explicit solved formulas involving this symbol
        for sol in analysis.get("lex_description", {}).get("explicit_solutions", []):
            if sol["target"] == clean_sym:
                details.append(f"Explicit solved form: \\({sol['latex']}\\)")
            elif clean_sym in sol.get("depends_on", []):
                sens = sol.get("sensitivities", {}).get(clean_sym)
                if sens:
                    target_m = symbols_map.get(sol["target"], {}).get("meaning", sol["target"])
                    t_ltx = symbol_to_latex(sol["target"])
                    details.append(
                        f"Marginal effect on \\({t_ltx}\\) ({target_m}): "
                        f"\\(\\frac{{\\partial {t_ltx}}}{{\\partial {ltx}}} = {sens['latex']} \\approx {sens['numeric']:.4g}\\) "
                        f"({sens['direction']})."
                    )

        if appearing_eqs:
            details.append("Appears in input equations: " + ", ".join(appearing_eqs))

        return {
            "title": f"Symbol \\({ltx}\\) — {meaning}",
            "category": "Active Variable" if role == "variable" else "Tunable Parameter",
            "latex": f"{ltx}",
            "domain_meaning": f"In your model, \\({ltx}\\) represents: {meaning}.",
            "mathematical_meaning": lex_role_desc,
            "details": details,
        }

    # ------------------------------------------------------------------
    # 2. Derivative / Sensitivity Query (e.g. "dY/dE", "∂Y/∂G", "dy/dx")
    # ------------------------------------------------------------------
    deriv_match = re.match(r"^(?:d|∂|\\partial)\s*([A-Za-z]\w*)\s*/\s*(?:d|∂|\\partial)\s*([A-Za-z]\w*)$", q)
    if deriv_match:
        num_v, den_v = deriv_match.group(1), deriv_match.group(2)
        num_m = symbols_map.get(num_v, {}).get("meaning", num_v)
        den_m = symbols_map.get(den_v, {}).get("meaning", den_v)
        num_ltx = symbol_to_latex(num_v)
        den_ltx = symbol_to_latex(den_v)

        # Look up in explicit solutions first
        for sol in analysis.get("lex_description", {}).get("explicit_solutions", []):
            if sol["target"] == num_v and den_v in sol.get("sensitivities", {}):
                s_info = sol["sensitivities"][den_v]
                return {
                    "title": f"Marginal Sensitivity \\(\\frac{{\\partial {num_ltx}}}{{\\partial {den_ltx}}}\\)",
                    "category": "Partial Derivative",
                    "latex": f"\\frac{{\\partial {num_ltx}}}{{\\partial {den_ltx}}} = {s_info['latex']} \\approx {s_info['numeric']:.4g}",
                    "domain_meaning": (
                        f"Measures how much {num_m} (\\({num_ltx}\\)) changes per 1-unit increase in {den_m} (\\({den_ltx}\\)), "
                        f"holding other free inputs constant: {s_info['direction']}."
                    ),
                    "mathematical_meaning": (
                        f"Computed symbolically by differentiating the \\(\\operatorname{{lex}}\\)-isolated closed form \\({sol['latex']}\\) with respect to \\({den_ltx}\\)."
                    ),
                    "details": [
                        f"Exact symbolic derivative: \\(\\frac{{\\partial {num_ltx}}}{{\\partial {den_ltx}}} = {s_info['latex']}\\)",
                        f"Evaluated at current baseline/slider state: \\({s_info['numeric']:.6g}\\)",
                    ],
                }

        # Try implicit differentiation on the first equation containing both!
        sym_locals = {nm: sp.Symbol(nm, real=True) for nm in symbols_map}
        if "__sym_lambda__" not in sym_locals and "lambda" in sym_locals:
            sym_locals["__sym_lambda__"] = sym_locals["lambda"]
        for peq in analysis.get("parsed_equations", []):
            if num_v in peq.get("symbols", []) and den_v in peq.get("symbols", []):
                try:
                    y_s = sym_locals.get(num_v, sp.Symbol(num_v, real=True))
                    x_s = sym_locals.get(den_v, sp.Symbol(den_v, real=True))
                    raw_c = re.sub(r"\blambda\b", "__sym_lambda__", peq["cleared_expr"])
                    expr = sp.sympify(raw_c, locals=sym_locals)
                    imp_d = -sp.diff(expr, x_s) / sp.diff(expr, y_s)
                    imp_d_simp = sp.simplify(imp_d)
                    return {
                        "title": f"Implicit Sensitivity \\(\\frac{{\\partial {num_ltx}}}{{\\partial {den_ltx}}}\\) along \\(f_{{{peq['index']}}}\\)",
                        "category": "Implicit Function Theorem",
                        "latex": f"\\frac{{\\partial {num_ltx}}}{{\\partial {den_ltx}}} = -\\frac{{\\partial F / \\partial {den_ltx}}}{{\\partial F / \\partial {num_ltx}}} = {sp.latex(imp_d_simp)}",
                        "domain_meaning": (
                            f"Local trade-off rate of {num_m} (\\({num_ltx}\\)) per unit change in {den_m} (\\({den_ltx}\\)) along constraint \\(f_{{{peq['index']}}}\\)."
                        ),
                        "mathematical_meaning": (
                            f"By the Implicit Function Theorem, valid wherever \\(\\frac{{\\partial F}}{{\\partial {num_ltx}}} = {sp.latex(sp.diff(expr, y_s))} \\neq 0\\)."
                        ),
                        "details": [f"Constraint used: \\({peq['cleared_latex']}\\)"],
                    }
                except Exception:
                    pass

    # ------------------------------------------------------------------
    # 3. Equation / Generator / Elimination ID Match (f1, eq1, g1, I1, sol1)
    # ------------------------------------------------------------------
    q_low = q.lower().replace("_", "").replace(" ", "")
    for peq in analysis.get("parsed_equations", []):
        if q_low in {peq["id"].lower(), f"eq{peq['index']}", f"equation{peq['index']}"}:
            return {
                "title": f"Input Equation \\(f_{{{peq['index']}}}\\)",
                "category": "Input Constraint",
                "latex": peq["latex"],
                "domain_meaning": peq["domain_explanation"],
                "mathematical_meaning": peq["math_explanation"],
                "details": peq.get("term_breakdown", []),
            }

    for gen in analysis.get("lex_description", {}).get("reduced_groebner_basis", []):
        if q_low in {gen["id"].lower(), f"basis{gen['index']}", f"generator{gen['index']}"}:
            rem_v_ltx = ", ".join(f"\\({symbol_to_latex(v)}\\)" for v in gen["variables_present"]) or "Constant"
            return {
                "title": f"Reduced \\(\\operatorname{{lex}}\\) Basis Generator \\(g_{{{gen['index']}}}\\)",
                "category": "Gröbner Basis Element",
                "latex": gen["latex"] + " = 0",
                "domain_meaning": gen["domain_explanation"],
                "mathematical_meaning": gen["math_explanation"],
                "details": [
                    f"Leading term under \\(\\operatorname{{lex}}\\): \\(\\operatorname{{LT}}(g_{{{gen['index']}}}) = {gen['leading_term_latex']}\\)",
                    f"Total polynomial degree: \\({gen['total_degree']}\\)",
                    f"Variables remaining in this generator: {rem_v_ltx}",
                ],
            }

    for elim in analysis.get("lex_description", {}).get("elimination_chain", []):
        if q_low in {elim["id"].lower().replace("_", ""), f"step{elim['step']}"}:
            surv_ltx = ", ".join(f"\\({gl}\\)" for gl in elim.get("generators_latex", []))
            return {
                "title": f"Elimination Ideal \\(I_{{{elim['step']}}}\\)",
                "category": "Lexicographic Projection Step",
                "latex": elim["ring_latex"],
                "domain_meaning": elim["domain_explanation"],
                "mathematical_meaning": elim["geometric_meaning"],
                "details": [f"Surviving equations: {surv_ltx}"],
            }

    # ------------------------------------------------------------------
    # 4. Concept Lookup (Contextualized to Current System!)
    # ------------------------------------------------------------------
    for c_key, (c_title, triggers) in CONCEPT_KEYS.items():
        if any(t in q.lower() for t in triggers):
            return _explain_concept_contextual(c_key, c_title, analysis, symbols_map)

    # ------------------------------------------------------------------
    # 5. Arbitrary Sub-Expression / Term Inspection
    # ------------------------------------------------------------------
    mentioned = [
        name for name in symbols_map
        if re.search(rf"\b{re.escape(name)}\b", q)
    ]
    if mentioned:
        desc_parts = [
            f"{s} ({symbols_map[s].get('meaning', s)})" for s in mentioned
        ]
        return {
            "title": f"Expression Inspection: {q}",
            "category": "Algebraic Sub-Expression",
            "latex": _safe_latex_snippet(q),
            "domain_meaning": (
                f"Combines {len(mentioned)} system symbol(s): " + ", ".join(desc_parts) + "."
            ),
            "mathematical_meaning": (
                "Evaluates the interaction among these quantities inside your system constraints. "
                "Tip: You can also query partial sensitivities directly like ∂"
                + (f"{mentioned[0]}/∂{mentioned[1]}" if len(mentioned) >= 2 else f"{vars_ordered[-1]}/∂{mentioned[0]}" if vars_ordered else "y/dx")
                + "."
            ),
            "details": [
                f"{s}: role = {symbols_map[s].get('role')}, meaning = {symbols_map[s].get('meaning')}"
                for s in mentioned
            ],
        }

    return {
        "title": f"No Direct Match for '{q}'",
        "category": "Tip",
        "latex": "",
        "domain_meaning": (
            f"Available symbols in your current system: {', '.join(symbols_map.keys())}. "
            f"You can also ask about equations (f1, g1, I1), sensitivities (dy/dx), or concepts (lex, Gröbner, elimination, variety, Jacobian, domain guard)."
        ),
        "mathematical_meaning": "Click any badge in the Lexicographic Description or Symbol Table for an instant breakdown.",
        "details": [],
    }


def _safe_latex_snippet(expr_str: str) -> str:
    try:
        return sp.latex(sp.sympify(expr_str.replace("^", "**")))
    except Exception:
        return ""


def _explain_concept_contextual(
    key: str,
    title: str,
    analysis: dict[str, Any],
    symbols_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    lex = analysis.get("lex_description", {})
    audit = analysis.get("critical_audit", {})
    vars_ord = lex.get("ordered_variables", [])
    ord_str = " > ".join(vars_ord) if vars_ord else "x > y > z"

    if key == "lex":
        first_v = vars_ord[0] if vars_ord else "x"
        first_m = symbols_map.get(first_v, {}).get("meaning", first_v)
        last_vars = ", ".join(vars_ord[1:]) if len(vars_ord) > 1 else first_v
        return {
            "title": title,
            "category": "Core Algebraic Engine",
            "latex": lex.get("ordering_latex", "\\operatorname{lex}"),
            "domain_meaning": (
                f"In your chosen priority ({ord_str}), '{first_v}' ({first_m}) is treated as the most expensive/dependent variable to eliminate first, "
                f"triangularizing the rules so downstream quantities ({last_vars}) govern the remaining landscape."
            ),
            "mathematical_meaning": (
                "Under lexicographic monomial order x₁ ≻ x₂ ≻ … ≻ xₙ, xᵃ >_lex xᵇ iff the leftmost nonzero entry of (a − b) is positive. "
                "Any monomial containing x₁ dominates every monomial in (x₂, …, xₙ) regardless of degree, forcing polynomial reduction to eliminate x₁ whenever algebraically possible."
            ),
            "details": [
                f"Active ordering: {lex.get('ordering_str', ord_str)}",
                "Critical Mathematician Note: Unlike grevlex (fastest to compute), lex can exhibit doubly-exponential worst-case degree growth, which is why we keep systems exact over Q and focused on low-dimensional visualization.",
            ],
        }

    if key == "groebner":
        n_gb = len(lex.get("reduced_groebner_basis", []))
        return {
            "title": title,
            "category": "Canonical Ideal Generators",
            "latex": "G_{\\operatorname{lex}}(I) = \\{g_1, \\dots, g_r\\}",
            "domain_meaning": (
                f"Rewrites your original {len(analysis.get('parsed_equations', []))} equation(s) into {n_gb} canonical, non-redundant balance rule(s) "
                f"with identical solutions, eliminating hidden algebraic circularities."
            ),
            "mathematical_meaning": (
                "A finite subset G ⊂ I is a reduced Gröbner basis under '>' if ⟨LT(G)⟩ = ⟨LT(I)⟩, every g ∈ G is monic, "
                "and no term of g is divisible by LT(g') for g' ≠ g. For a fixed monomial order, the reduced Gröbner basis of an ideal I ≠ {0} is unique."
            ),
            "details": [
                f"Algebraic class of current input: {audit.get('algebraic_class', 'Polynomial')}",
                f"Computed over exact rational numbers Q: {audit.get('exact_rationalization_applied', True)}",
            ],
        }

    if key == "elimination":
        return {
            "title": title,
            "category": "Elimination Theorem",
            "latex": "I_k = I \\cap K[x_{k+1}, \\dots, x_n], \\quad G_k = G_{\\operatorname{lex}} \\cap K[x_{k+1}, \\dots, x_n]",
            "domain_meaning": (
                "Algebraic 'shadow-casting': removes intermediate variables one by one so you can directly see the relationship among the variables plotted in 3D."
            ),
            "mathematical_meaning": (
                "By the Elimination Theorem, if G is a Gröbner basis of I under lex(x₁ ≻ … ≻ xₙ), then G ∩ K[x_{k+1}, …, xₙ] is automatically a Gröbner basis of the k-th elimination ideal I_k. "
                "Geometrically (over ℂ, Closure Theorem), V(I_k) is the smallest affine variety containing the coordinate projection π_k(V(I))."
            ),
            "details": [
                f"Elimination steps in current system: {len(lex.get('elimination_chain', []))}",
            ],
        }

    if key == "variety":
        return {
            "title": title,
            "category": "Geometric Locus",
            "latex": "V_{\\mathbb{R}}(I) = \\{\\mathbf{x} \\in \\mathbb{R}^n : f(\\mathbf{x}) = 0 \\; \\forall f \\in I\\}",
            "domain_meaning": (
                "The exact geometric shape (points, curve, or surface) where every equation in your system holds simultaneously."
            ),
            "mathematical_meaning": audit.get(
                "real_vs_complex_note",
                "Crucial distinction: Commutative algebra theorems (Hilbert's Nullstellensatz, Bézout's Theorem) count solutions over algebraically closed ℂ, whereas 3D visualization plots only the real slice V_ℝ(I) = V_ℂ(I) ∩ ℝⁿ.",
            ),
            "details": [audit.get("structural_balance", "")],
        }

    if key == "guard":
        guards = audit.get("domain_guards", [])
        return {
            "title": title,
            "category": "Critical Mathematician Safeguard",
            "latex": "\\frac{P(\\mathbf{x})}{Q(\\mathbf{x})} = 0 \\iff P(\\mathbf{x}) = 0 \\; \\wedge \\; Q(\\mathbf{x}) \\neq 0",
            "domain_meaning": (
                "When an equation divides by a quantity, any point making that denominator zero is physically/mathematically undefined (a division-by-zero hole or asymptote) and must be excluded."
            ),
            "mathematical_meaning": (
                "Clearing denominators embeds the quasi-affine locus V(P) \\ V(Q) into the closed variety V(P). "
                f"Active denominator exclusions in your system: {len(guards)}."
            ),
            "details": [g["expr"] + " ≠ 0" for g in guards] or ["No rational denominators present in current equations."],
        }

    if key == "jacobian":
        return {
            "title": title,
            "category": "Differential Topology Check",
            "latex": "J_F(\\mathbf{x}) = \\left[ \\frac{\\partial F_i}{\\partial x_j} \\right]",
            "domain_meaning": (
                "Checks whether your system's surfaces meet cleanly (smooth manifold with a well-defined tangent plane) or pinch/self-intersect at critical bottlenecks."
            ),
            "mathematical_meaning": audit.get("jacobian_summary", "By the Implicit Function Theorem, V(F) is a smooth manifold of dimension n - m near x₀ whenever rank J_F(x₀) = m."),
            "details": [],
        }

    if key == "quotient":
        return {
            "title": title,
            "category": "Algebraic Dimension & Multiplicity",
            "latex": "\\dim_K(K[\\mathbf{x}]/I)",
            "domain_meaning": (
                "Tells you whether the equations pin down a finite set of isolated balance points (0D) or leave continuous degrees of freedom (1D curve, 2D surface)."
            ),
            "mathematical_meaning": (
                f"Quotient vector-space dimension: {lex.get('quotient_dimension', 'N/A')}. "
                "By Macaulay's theorem, dim_K(K[x]/I) equals the number of standard monomials not divisible by any LT(g), which equals the number of complex roots counted with multiplicity iff dim(I) = 0."
            ),
            "details": [f"Estimated real geometry: {lex.get('geometry_summary', '')}"],
        }

    # geogebra
    axes = analysis.get("visualization", {}).get("geogebra", {}).get("axes_mapping", {})
    return {
        "title": title,
        "category": "3D Visualization Bridge",
        "latex": f"(x, y, z)_{{\\text{{GeoGebra}}}} \\leftrightarrow ({axes.get('x', 'x')}, {axes.get('y', 'y')}, {axes.get('z', 'z')})",
        "domain_meaning": (
            "Maps up to 3 of your system's variables onto GeoGebra 3D's spatial axes while binding every parameter to an interactive slider."
        ),
        "mathematical_meaning": (
            "GeoGebra 3D natively reserves (x, y, z) for ℝ³ spatial coordinates and treats 'e' and 'i' as Euler/imaginary constants. "
            "Our compiler safely aliases your variable names onto (x, y, z) and injects exact algebraic/parametric surfaces via deployggb.js."
        ),
        "details": [f"{k.upper()}-axis: {v or '(unused)'}" for k, v in axes.items()],
    }
