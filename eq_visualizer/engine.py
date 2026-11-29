"""
Core Mathematical & Visualization Engine for Equation Systems.

Implements with Critical Mathematical Rigor:
1. Safe symbolic parsing avoiding SymPy constant collisions (E, I, S, N, Q, O, lambda).
2. Exact decimal-to-Q rationalization so Buchberger's algorithm never suffers
   floating-point remainder drift.
3. Rational denominator clearing P(x)/Q(x) = 0 -> P(x) = 0 with explicit Zariski-open
   non-degeneracy domain guards Q(x) != 0 and spurious-root filtering.
4. Certified Lexicographic (lex) Gröbner basis, full Elimination Ideal chain
   I_k = I ∩ Q[v_{k+1}, ..., v_n], closed-form symbolic variable isolation,
   Jacobian rank / singular locus audit, and Real vs. Complex variety analysis.
5. Transcendental / non-polynomial fallback: flags why polynomial ideals do not
   apply globally, performs symbolic triangular elimination where solvable, and
   compiles exact 3D/2D representations.
6. Dual Visualization Compiler:
   - GeoGebra 3D AST-safe command generator (axis mapping, sliders, surfaces,
     intersection curves, witness points).
   - Plotly 1D / 2D / 3D numerical contour, isosurface, and zero-locus sampler.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any

import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from eq_visualizer.lexicon import (
    build_interactive_explanation,
    detect_domain_context,
    guess_symbol_metadata,
    normalize_symbol_roles,
    symbol_to_latex,
)

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

ALLOWED_FUNCTIONS: dict[str, Any] = {
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "ln": sp.log,
    "log": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
    "Abs": sp.Abs,
    "pi": sp.pi,
}

PYTHON_KEYWORDS_ALIAS = {
    "lambda": "__sym_lambda__",
}


# --------------------------------------------------------------------------- #
# Curated Presets Across Geometry, Macroeconomics, Rational & Transcendental
# --------------------------------------------------------------------------- #
PRESETS: dict[str, dict[str, Any]] = {
    "islm_macro": {
        "name": "Macroeconomics: 4D IS-LM Equilibrium (r > Y > E > G)",
        "category": "Applied Macro-Geometry",
        "equations": [
            "0.5*r + 0.4*Y + 1.2*E - G = 0",
            "-r + 0.5*Y - 50 = 0",
        ],
        "domain": [5.0, 60.0],
        "description": "Eliminates interest rate r first under lex(r > Y > E > G), projecting a 4D linear macroeconomic system onto the exact 3D equilibrium surface Y*(E, G).",
        "symbols": [
            {"name": "r", "role": "variable", "value": 10.0, "meaning": "Real interest rate (borrowing cost, eliminated first by lex)"},
            {"name": "Y", "role": "variable", "value": 120.0, "meaning": "Aggregate economic output (Real GDP)"},
            {"name": "E", "role": "variable", "value": 20.0, "meaning": "Energy price index (oil & gas input cost)"},
            {"name": "G", "role": "variable", "value": 17.0, "meaning": "Government fiscal expenditure (public spending)"},
        ],
    },
    "sphere_plane_3d": {
        "name": "3D Geometry: Sphere & Plane Intersection Curve",
        "category": "3D Manifolds & Intersections",
        "equations": [
            "x^2 + y^2 + z^2 = R^2",
            "x + y + z = 1",
        ],
        "domain": [-3.0, 3.0],
        "description": "Sphere of tunable radius R sliced by plane x + y + z = 1. Lexicographic elimination of x reveals the elliptical shadow in (y, z).",
        "symbols": [
            {"name": "x", "role": "variable", "value": 0.0, "meaning": "Primary horizontal coordinate (1st spatial axis)"},
            {"name": "y", "role": "variable", "value": 0.0, "meaning": "Secondary depth coordinate (2nd spatial axis)"},
            {"name": "z", "role": "variable", "value": 0.0, "meaning": "Vertical height coordinate (3rd spatial axis)"},
            {"name": "R", "role": "parameter", "value": 2.0, "meaning": "Sphere radius parameter"},
        ],
    },
    "twisted_cubic": {
        "name": "Algebraic Curve: Twisted Cubic & Lex Projection",
        "category": "Elimination Ideals",
        "equations": [
            "y - x^2 = 0",
            "z - x^3 = 0",
        ],
        "domain": [-2.0, 2.0],
        "description": "1D affine twisted cubic curve in R³. Under lex(x > y > z), eliminating x produces the cuspidal shadow y³ - z² = 0.",
        "symbols": [
            {"name": "x", "role": "variable", "value": 1.0, "meaning": "Curve generator coordinate x"},
            {"name": "y", "role": "variable", "value": 1.0, "meaning": "Parabolic coordinate y = x²"},
            {"name": "z", "role": "variable", "value": 1.0, "meaning": "Cubic elevation coordinate z = x³"},
        ],
    },
    "circle_hyperbola_2d": {
        "name": "0D System: Circle & Hyperbola (4 Exact Real Roots)",
        "category": "Zero-Dimensional Systems",
        "equations": [
            "x^2 + y^2 = 4",
            "x*y = 1",
        ],
        "domain": [-3.0, 3.0],
        "description": "Two plane curves intersecting in 4 isolated points. Lexicographic elimination reduces the system to the univariate quartic y⁴ - 4y² + 1 = 0.",
        "symbols": [
            {"name": "x", "role": "variable", "value": 1.0, "meaning": "Horizontal plane coordinate x"},
            {"name": "y", "role": "variable", "value": 1.0, "meaning": "Vertical plane coordinate y"},
        ],
    },
    "whitney_umbrella": {
        "name": "Singular Surface: Whitney Umbrella (x² - y²z = 0)",
        "category": "Singularities & Jacobian Audit",
        "equations": [
            "x^2 - y^2 * z = 0",
        ],
        "domain": [-2.5, 2.5],
        "description": "Classic non-manifold algebraic surface with a pinch-point singularity at the origin where the Jacobian vanishes.",
        "symbols": [
            {"name": "x", "role": "variable", "value": 0.0, "meaning": "Horizontal cross-axis x"},
            {"name": "y", "role": "variable", "value": 0.0, "meaning": "Pinch fold coordinate y"},
            {"name": "z", "role": "variable", "value": 0.0, "meaning": "Vertical handle axis z"},
        ],
    },
    "rational_clearing": {
        "name": "Rational System: Paraboloid Ratio with Domain Guard",
        "category": "Rational Clearing & Guards",
        "equations": [
            "(x^2 + y^2) / (z - 1) = 1",
            "x - y = 0",
        ],
        "domain": [-3.0, 4.0],
        "description": "Demonstrates clearing rational denominator (z - 1) while enforcing the strict Zariski-open guard z - 1 ≠ 0 so the undefined vertex (0, 0, 1) is flagged.",
        "symbols": [
            {"name": "x", "role": "variable", "value": 1.0, "meaning": "Primary horizontal coordinate x"},
            {"name": "y", "role": "variable", "value": 1.0, "meaning": "Secondary horizontal coordinate y"},
            {"name": "z", "role": "variable", "value": 2.0, "meaning": "Vertical paraboloid height z (restricted: z ≠ 1)"},
        ],
    },
    "wavelet_transcendental": {
        "name": "Transcendental Surface: Damped Morlet Wave Packet",
        "category": "Transcendental Fallback",
        "equations": [
            "z = A * exp(-(x^2 + y^2) / 4) * cos(2*x)",
        ],
        "domain": [-3.5, 3.5],
        "description": "Non-polynomial surface: engine flags why polynomial Gröbner bases do not apply, symbolically isolates z, and renders smoothly in GeoGebra 3D & Plotly.",
        "symbols": [
            {"name": "z", "role": "variable", "value": 1.0, "meaning": "Wave packet vertical displacement z"},
            {"name": "x", "role": "variable", "value": 0.0, "meaning": "Carrier propagation coordinate x"},
            {"name": "y", "role": "variable", "value": 0.0, "meaning": "Transverse Gaussian decay coordinate y"},
            {"name": "A", "role": "parameter", "value": 1.8, "meaning": "Wave packet peak amplitude A"},
        ],
    },
}


# --------------------------------------------------------------------------- #
# Safe Parsing & Exact Rationalization Helpers
# --------------------------------------------------------------------------- #
def _extract_raw_tokens(equations: list[str]) -> list[str]:
    """Extract identifier tokens in order of first appearance, excluding math functions."""
    seen: list[str] = []
    for eq in equations:
        for m in re.finditer(r"[A-Za-z_][A-Za-z0-9_]*", eq):
            tok = m.group(0)
            if tok in ALLOWED_FUNCTIONS:
                continue
            if tok not in seen:
                seen.append(tok)
    return seen


def _preprocess_equation_text(text: str, single_char_symbols: set[str]) -> str:
    """
    1. Replace standalone Python keyword 'lambda' with '__sym_lambda__'.
    2. Normalize Unicode minus '−' and multiplication '·' / '×'.
    3. Split 2-letter concatenations of already-known single-char variables (e.g. 'xy' -> 'x*y').
    """
    out = (
        text.replace("−", "-")
        .replace("–", "-")
        .replace("·", "*")
        .replace("×", "*")
    )
    out = re.sub(r"\blambda\b", "__sym_lambda__", out)

    def _maybe_split_pair(match: re.Match[str]) -> str:
        word = match.group(0)
        if word in ALLOWED_FUNCTIONS or word == "__sym_lambda__":
            return word
        if len(word) == 2 and word[0] in single_char_symbols and word[1] in single_char_symbols:
            return f"{word[0]}*{word[1]}"
        return word

    if single_char_symbols:
        out = re.sub(r"\b[A-Za-z]{2}\b", _maybe_split_pair, out)
    return out


def safe_parse_equations(equation_strings: list[str]) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Safely parse a list of equation strings into SymPy LHS - RHS expressions,
    protecting symbols like E, I, S, N, Q, O, lambda from SymPy/Python collisions.
    Returns (parsed_records, ordered_symbol_names).
    """
    clean_lines = [line.strip() for line in equation_strings if line and line.strip()]
    if not clean_lines:
        raise ValueError("Please provide at least one equation.")

    raw_tokens = _extract_raw_tokens(clean_lines)
    single_chars = {t for t in raw_tokens if len(t) == 1}

    # Re-scan after optional 2-char split
    preprocessed_lines = [_preprocess_equation_text(line, single_chars) for line in clean_lines]
    all_tokens: list[str] = []
    for pl in preprocessed_lines:
        for m in re.finditer(r"[A-Za-z_][A-Za-z0-9_]*", pl):
            tok = m.group(0)
            if tok in ALLOWED_FUNCTIONS:
                continue
            real_name = "lambda" if tok == "__sym_lambda__" else tok
            if real_name not in all_tokens:
                all_tokens.append(real_name)

    local_dict: dict[str, Any] = dict(ALLOWED_FUNCTIONS)
    for sym_name in all_tokens:
        sym_obj = sp.Symbol(sym_name, real=True)
        local_dict[sym_name] = sym_obj
        if sym_name == "lambda":
            local_dict["__sym_lambda__"] = sym_obj

    records: list[dict[str, Any]] = []
    for idx, (orig, prep) in enumerate(zip(clean_lines, preprocessed_lines), start=1):
        if prep.count("=") > 1:
            raise ValueError(f"Equation {idx} ('{orig}') contains multiple '=' signs.")
        try:
            if "=" in prep:
                lhs_s, rhs_s = prep.split("=", 1)
                lhs = parse_expr(lhs_s.strip(), local_dict=local_dict, transformations=TRANSFORMATIONS)
                rhs = parse_expr(rhs_s.strip(), local_dict=local_dict, transformations=TRANSFORMATIONS)
                expr = lhs - rhs
                display_latex = f"{sp.latex(lhs)} = {sp.latex(rhs)}"
            else:
                expr = parse_expr(prep, local_dict=local_dict, transformations=TRANSFORMATIONS)
                lhs, rhs = expr, sp.Integer(0)
                display_latex = f"{sp.latex(expr)} = 0"
        except Exception as exc:
            raise ValueError(f"Could not parse equation {idx} ('{orig}'): {exc}") from exc

        eq_syms = [s for s in all_tokens if sp.Symbol(s, real=True) in expr.free_symbols]
        records.append({
            "index": idx,
            "id": f"f{idx}",
            "raw": orig,
            "lhs": lhs,
            "rhs": rhs,
            "expr_raw": expr,
            "display_latex": display_latex,
            "symbols": eq_syms,
        })

    # Keep only symbols that genuinely appear as free_symbols in at least one equation
    used_symbols: list[str] = []
    for s in all_tokens:
        if any(s in r["symbols"] for r in records):
            used_symbols.append(s)

    return records, used_symbols


def exactify_rationals(expr: sp.Expr) -> tuple[sp.Expr, list[str]]:
    """
    Convert all floating-point literals in `expr` to exact Decimal Rationals in Q
    (e.g., 0.5 -> 1/2, 1.2 -> 6/5) so Gröbner basis division never suffers float drift.
    """
    conversions: list[str] = []

    def _is_float(node: sp.Basic) -> bool:
        return isinstance(node, sp.Float)

    def _to_rational(node: sp.Float) -> sp.Rational:
        s_val = format(float(node), ".12g")
        rat = sp.Rational(s_val)
        if rat.q != 1:
            rec = f"\\({s_val} \\to \\frac{{{rat.p}}}{{{rat.q}}}\\)"
            if rec not in conversions:
                conversions.append(rec)
        return rat

    exact_expr = expr.replace(_is_float, _to_rational)
    return exact_expr, conversions


def _sup_int(n: int) -> str:
    """Format an integer as Unicode superscript (e.g., 3 -> '³', 4 -> '⁴')."""
    return str(n).translate(str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))


def _compute_krull_dim(gb_exprs: list[sp.Expr], var_syms: list[sp.Symbol]) -> int:
    """
    Compute the exact Krull dimension of a polynomial ideal from its Gröbner basis
    leading monomials LM(G): max |S| over subsets S of variables containing no LM support.
    """
    n = len(var_syms)
    if n == 0:
        return 0
    non_zero = [g for g in gb_exprs if g != 0]
    if not non_zero:
        return n
    lm_masks: list[int] = []
    for g in non_zero:
        if g.is_Number:
            return -1
        po = g.as_poly(*var_syms)
        if po is None:
            continue
        lm = po.LM(order="lex")
        mask = 0
        for idx, exp in enumerate(lm):
            if exp > 0:
                mask |= (1 << idx)
        if mask == 0:
            return -1
        lm_masks.append(mask)
    if not lm_masks:
        return n
    if n > 12:
        return max(0, n - len(non_zero))
    # Search subsets from largest size down to 0
    for size in range(n, 0, -1):
        for comb in itertools.combinations(range(n), size):
            s_mask = 0
            for idx in comb:
                s_mask |= (1 << idx)
            # Independent set iff no leading monomial support is contained in S
            if all((lm_m & ~s_mask) != 0 for lm_m in lm_masks):
                return size
    return 0


def _is_nonvanishing_coeff(lc: sp.Expr) -> bool:
    """Return True if leading coefficient lc is strictly non-vanishing on R^n (e.g. non-zero constant or exp(...))."""
    if lc.is_number:
        return lc != 0
    if lc.is_positive or lc.is_negative:
        return True
    factors = sp.Mul.make_args(sp.simplify(lc))
    return all(
        (f.is_number and f != 0)
        or isinstance(f, sp.exp)
        or bool(f.is_positive)
        or bool(f.is_negative)
        for f in factors
    )


def _sympy_to_geogebra(expr: sp.Expr) -> str:
    """Convert a SymPy expression (already mapped to x, y, z and numeric params) to GeoGebra syntax."""
    # Round long floats/rationals cleanly to float literals so GeoGebra parses rapidly
    def _rat_to_dec(node: sp.Basic) -> sp.Basic:
        if isinstance(node, sp.Rational) and not isinstance(node, sp.Integer):
            return sp.Float(round(float(node), 8))
        return node

    clean = expr.replace(
        lambda a: isinstance(a, sp.Rational) and not isinstance(a, sp.Integer),
        _rat_to_dec,
    )
    txt = str(clean)
    txt = txt.replace("**", "^")
    txt = re.sub(r"\blog\s*\(", "ln(", txt)
    txt = re.sub(r"\bAbs\s*\(", "abs(", txt)
    return txt


# --------------------------------------------------------------------------- #
# Main Engine Class
# --------------------------------------------------------------------------- #
class EquationVisualizationEngine:
    """
    Decoupled, mathematically rigorous engine for:
    1. Symbol extraction & pre-integrated meaning guesses
    2. Exact Lexicographic (lex) algebraic reduction & critical diagnostics
    3. Dual GeoGebra 3D + Plotly visualization compilation
    4. Interactive explanation of any symbol, equation, derivative, or concept
    """

    def get_presets(self) -> dict[str, dict[str, Any]]:
        return PRESETS

    def parse_and_guess_symbols(
        self,
        equations: list[str],
        existing_symbols: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """
        Parse equations, detect all symbols, and return pre-integrated guesses
        while preserving any user-edited meanings/roles from `existing_symbols`.
        """
        records, sym_names = safe_parse_equations(equations)
        domain_ctx = detect_domain_context(sym_names)

        existing_map: dict[str, dict[str, Any]] = {}
        if existing_symbols:
            for item in existing_symbols:
                if "name" in item:
                    existing_map[item["name"]] = item

        # Preserve user's custom ordering for symbols that still exist, append new ones.
        # When no existing ordering is supplied and standard spatial coordinates {x, y, z, w}
        # are used, sort those spatial coordinates in canonical Cox-Little-O'Shea lex(x > y > z > w) order.
        ordered_names: list[str] = []
        if existing_symbols:
            for item in existing_symbols:
                nm = item.get("name")
                if nm in sym_names and nm not in ordered_names:
                    ordered_names.append(nm)
            for nm in sym_names:
                if nm not in ordered_names:
                    ordered_names.append(nm)
        else:
            canonical_spatial = [c for c in ("x", "y", "z", "w") if c in sym_names]
            if len(canonical_spatial) >= 2:
                ordered_names.extend(canonical_spatial)
            for nm in sym_names:
                if nm not in ordered_names:
                    ordered_names.append(nm)

        guesses: list[dict[str, Any]] = []
        for nm in ordered_names:
            g = guess_symbol_metadata(nm, ordered_names, context_domain=domain_ctx)
            if nm in existing_map:
                prev = existing_map[nm]
                if prev.get("meaning"):
                    g["meaning"] = prev["meaning"]
                if prev.get("role") in {"variable", "parameter"}:
                    g["role"] = prev["role"]
                if prev.get("value") is not None:
                    try:
                        g["value"] = float(prev["value"])
                    except (TypeError, ValueError):
                        pass
            guesses.append(g)

        guesses = normalize_symbol_roles(guesses)
        return {
            "domain_detected": domain_ctx,
            "equation_count": len(records),
            "symbols": guesses,
            "parsed_preview": [
                {"id": r["id"], "raw": r["raw"], "latex": r["display_latex"], "symbols": r["symbols"]}
                for r in records
            ],
        }

    # ----------------------------------------------------------------------- #
    # Full Pipeline: Equations + Lexicon -> Lex Description -> Visualization
    # ----------------------------------------------------------------------- #
    def analyze_system(
        self,
        equations: list[str],
        symbols_config: list[dict[str, Any]] | None = None,
        domain: list[float] | None = None,
        axis_vars: list[str] | None = None,
        slice_values: dict[str, float] | None = None,
        resolution: int = 28,
    ) -> dict[str, Any]:
        records, detected_names = safe_parse_equations(equations)
        if not detected_names:
            raise ValueError("Equations do not contain any symbolic variables to analyze or plot.")

        # Merge / build complete symbol metadata
        guessed_bundle = self.parse_and_guess_symbols(equations, existing_symbols=symbols_config)
        symbols_list: list[dict[str, Any]] = guessed_bundle["symbols"]
        symbols_map: dict[str, dict[str, Any]] = {s["name"]: s for s in symbols_list}

        var_configs = [s for s in symbols_list if s["role"] == "variable"]
        param_configs = [s for s in symbols_list if s["role"] == "parameter"]
        if not var_configs:
            # Promote first symbol if user marked everything as parameter
            symbols_list[0]["role"] = "variable"
            var_configs = [symbols_list[0]]
            param_configs = symbols_list[1:]

        ordered_var_names = [v["name"] for v in var_configs]
        var_syms = [sp.Symbol(nm, real=True) for nm in ordered_var_names]
        param_syms = {p["name"]: sp.Symbol(p["name"], real=True) for p in param_configs}
        param_values_float = {p["name"]: float(p.get("value", 1.0)) for p in param_configs}
        param_values_rat = {
            sp.Symbol(nm, real=True): sp.Rational(format(val, ".12g"))
            for nm, val in param_values_float.items()
        }

        dom = domain if (domain and len(domain) == 2 and domain[0] < domain[1]) else [-4.0, 4.0]
        d_min, d_max = float(dom[0]), float(dom[1])
        res = max(14, min(int(resolution), 50))

        # ------------------------------------------------------------------- #
        # Step A: Exact Q-Rationalization, Rational Clearing & Poly Check
        # ------------------------------------------------------------------- #
        all_rat_conversions: list[str] = []
        domain_guards: list[dict[str, Any]] = []
        parsed_eq_out: list[dict[str, Any]] = []
        cleared_symbolic_exprs: list[sp.Expr] = []   # keeps parameters symbolic
        cleared_specialized_exprs: list[sp.Expr] = []  # parameters substituted in Q
        all_polynomial_in_vars = True
        non_polynomial_reasons: list[str] = []

        for rec in records:
            exact_e, convs = exactify_rationals(rec["expr_raw"])
            for c in convs:
                if c not in all_rat_conversions:
                    all_rat_conversions.append(c)

            # Extract numerator & denominator BEFORE cancellation to capture exact domain guard Q != 0
            tog = sp.together(exact_e)
            raw_num, raw_den = tog.as_numer_denom()

            guard_latex = None
            if any(s in raw_den.free_symbols for s in var_syms) or any(
                s in raw_den.free_symbols for s in param_syms.values()
            ):
                domain_guards.append({
                    "equation_id": rec["id"],
                    "expr": str(raw_den),
                    "sympy_expr": sp.expand(raw_den.xreplace(param_values_rat)),
                    "latex": f"{sp.latex(raw_den)} \\neq 0",
                    "reason": f"Denominator of {rec['id']} must be non-zero to prevent division by zero.",
                })
                guard_latex = f"{sp.latex(raw_den)} \\neq 0"

            # Cancel common factors valid on the open set Q != 0
            cancelled_num, _ = sp.together(sp.cancel(exact_e)).as_numer_denom()
            spec_expr = sp.expand(cancelled_num.xreplace(param_values_rat))

            cleared_symbolic_exprs.append(cancelled_num)
            cleared_specialized_exprs.append(spec_expr)

            # Check if spec_expr is a true multivariate polynomial in var_syms
            poly_obj = spec_expr.as_poly(*var_syms)
            is_poly = poly_obj is not None
            deg = int(poly_obj.total_degree()) if poly_obj is not None else None
            if not is_poly:
                all_polynomial_in_vars = False
                non_polynomial_reasons.append(
                    f"{rec['id']} ('{rec['raw']}') contains non-polynomial terms in ({', '.join(ordered_var_names)})."
                )

            # Synthesize plain-domain & mathematical explanations for this equation
            sym_meanings_str = ", ".join(
                f"{sn} ({symbols_map[sn]['meaning']})" for sn in rec["symbols"] if sn in symbols_map
            )
            domain_expl = (
                f"Links {sym_meanings_str} under a simultaneous balance constraint."
                if sym_meanings_str
                else "Defines a structural constraint."
            )
            if guard_latex:
                domain_expl += f" Valid on the open domain where {raw_den} ≠ 0."

            math_expl = (
                f"Multivariate polynomial constraint of total degree {deg} in Q[{', '.join(ordered_var_names)}]."
                if is_poly
                else f"Non-polynomial / transcendental constraint in ({', '.join(ordered_var_names)})."
            )

            # Term-by-term breakdown
            term_breakdown = _describe_terms(cancelled_num, symbols_map)

            parsed_eq_out.append({
                "index": rec["index"],
                "id": rec["id"],
                "raw": rec["raw"],
                "latex": rec["display_latex"],
                "cleared_expr": str(cancelled_num),
                "cleared_latex": f"{sp.latex(cancelled_num)} = 0",
                "guard_latex": guard_latex,
                "is_polynomial": is_poly,
                "total_degree": deg,
                "symbols": rec["symbols"],
                "domain_explanation": domain_expl,
                "math_explanation": math_expl,
                "term_breakdown": term_breakdown,
            })

        # ------------------------------------------------------------------- #
        # Step B: Lexicographic (lex) Description & Elimination Chain
        # ------------------------------------------------------------------- #
        lex_desc = self._compute_lex_description(
            cleared_specialized_exprs=cleared_specialized_exprs,
            cleared_symbolic_exprs=cleared_symbolic_exprs,
            var_syms=var_syms,
            ordered_var_names=ordered_var_names,
            param_configs=param_configs,
            param_values_float=param_values_float,
            symbols_map=symbols_map,
            all_polynomial=all_polynomial_in_vars,
            domain_guards=domain_guards,
            domain=(d_min, d_max),
        )

        # ------------------------------------------------------------------- #
        # Step C: Critical Mathematician Audit
        # ------------------------------------------------------------------- #
        critical_audit = self._build_critical_audit(
            cleared_specialized_exprs=cleared_specialized_exprs,
            var_syms=var_syms,
            ordered_var_names=ordered_var_names,
            param_configs=param_configs,
            all_polynomial=all_polynomial_in_vars,
            non_poly_reasons=non_polynomial_reasons,
            rat_conversions=all_rat_conversions,
            domain_guards=domain_guards,
            lex_desc=lex_desc,
        )

        # ------------------------------------------------------------------- #
        # Step D: Dual Visualization Payload (GeoGebra 3D + Plotly)
        # ------------------------------------------------------------------- #
        visualization = self._build_visualization(
            cleared_specialized_exprs=cleared_specialized_exprs,
            lex_desc=lex_desc,
            var_syms=var_syms,
            ordered_var_names=ordered_var_names,
            param_configs=param_configs,
            symbols_map=symbols_map,
            axis_vars=axis_vars,
            slice_values=slice_values,
            domain=(d_min, d_max),
            resolution=res,
        )

        # Build concise per-step overviews tailored to the live equation system
        axes_map = visualization["geogebra"]["axes_mapping"]
        axes_pairs = [
            f"{k.upper()} = {v}" for k, v in axes_map.items() if v
        ]
        n_eqs = len(parsed_eq_out)
        n_vars = len(ordered_var_names)
        n_params = len(param_configs)
        step_overviews = {
            "step1": {
                "title": "Step 1 · Equations & Symbol Semantics",
                "brief": (
                    f"Parses your {n_eqs} equation(s) safely and maps all {len(symbols_list)} symbol(s) "
                    f"({n_vars} active variable(s), {n_params} slider parameter(s)) to pre-integrated domain meanings. "
                    f"Setting variable order defines which unknowns get eliminated first."
                ),
                "math_snapshot_latex": "\\begin{cases} " + " \\\\ ".join(p["latex"] for p in parsed_eq_out) + " \\end{cases}",
            },
            "step2": {
                "title": "Step 2 · Lexicographic (lex) Description",
                "brief": (
                    f"Converts decimals to exact fractions in \\(\\mathbb{{Q}}\\), enforces {len(critical_audit['domain_guards'])} denominator guard(s), "
                    f"and reduces the ideal under \\({lex_desc['ordering_latex']}\\) into canonical triangular equations and partial sensitivities."
                ),
                "math_snapshot_latex": (
                    lex_desc["explicit_solutions"][0]["latex"]
                    if lex_desc["explicit_solutions"]
                    else (lex_desc["reduced_groebner_basis"][0]["latex"] + " = 0" if lex_desc["reduced_groebner_basis"] else lex_desc["ordering_latex"])
                ),
            },
            "step3": {
                "title": "Step 3 · Integrated GeoGebra 3D & Plotly Visualization",
                "brief": (
                    f"Projects the reduced locus onto ({', '.join(axes_pairs) or 'viewport axes'}), "
                    f"syncing live surfaces, intersection curves, and witness points to GeoGebra 3D alongside a companion Plotly zero-locus preview."
                ),
                "math_snapshot_latex": (
                    visualization["plotted_equations_latex"][0]
                    if visualization["plotted_equations_latex"]
                    else ""
                ),
            },
            "step4": {
                "title": "Step 4 · Interactive Meaning Inspector & Audit",
                "brief": (
                    "Click any symbol, generator, elimination ideal, or partial derivative—or type your own query—to see both "
                    "its plain-domain meaning (built from Step 1) and its rigorous algebraic/geometric role."
                ),
                "math_snapshot_latex": lex_desc["ring_latex"],
            },
        }

        result = {
            "symbols": symbols_list,
            "parsed_equations": parsed_eq_out,
            "lex_description": lex_desc,
            "critical_audit": critical_audit,
            "visualization": visualization,
            "step_overviews": step_overviews,
        }

        # Precompute default spotlight explanation (for first solved equation or first lex generator)
        default_query = (
            lex_desc["reduced_groebner_basis"][0]["id"]
            if lex_desc["reduced_groebner_basis"]
            else parsed_eq_out[0]["id"]
        )
        result["spotlight_explanation"] = build_interactive_explanation(
            default_query, result, symbols_map
        )
        return result

    def explain_query(
        self,
        query: str,
        equations: list[str],
        symbols_config: list[dict[str, Any]] | None = None,
        domain: list[float] | None = None,
        axis_vars: list[str] | None = None,
        slice_values: dict[str, float] | None = None,
    ) -> dict[str, Any]:
        analysis = self.analyze_system(
            equations=equations,
            symbols_config=symbols_config,
            domain=domain,
            axis_vars=axis_vars,
            slice_values=slice_values,
            resolution=18,
        )
        symbols_map = {s["name"]: s for s in analysis["symbols"]}
        return build_interactive_explanation(query, analysis, symbols_map)

    # ----------------------------------------------------------------------- #
    # Internal: Lexicographic Gröbner Basis, Elimination Chain & Solutions
    # ----------------------------------------------------------------------- #
    def _compute_lex_description(
        self,
        cleared_specialized_exprs: list[sp.Expr],
        cleared_symbolic_exprs: list[sp.Expr],
        var_syms: list[sp.Symbol],
        ordered_var_names: list[str],
        param_configs: list[dict[str, Any]],
        param_values_float: dict[str, float],
        symbols_map: dict[str, dict[str, Any]],
        all_polynomial: bool,
        domain_guards: list[dict[str, Any]],
        domain: tuple[float, float],
    ) -> dict[str, Any]:
        ord_latex_inner = " \\succ ".join(symbol_to_latex(v) for v in ordered_var_names)
        ordering_str = f"lex({' > '.join(ordered_var_names)})"
        ordering_latex = f"\\operatorname{{lex}}({ord_latex_inner})"

        vars_ltx = ", ".join(symbol_to_latex(v) for v in ordered_var_names)
        if param_configs:
            p_ltx = ", ".join(
                f"{symbol_to_latex(p['name'])}={p['value']:g}" for p in param_configs
            )
            ring_latex = f"\\mathbb{{Q}}[{vars_ltx}] \\; \\big|_{{{p_ltx}}}"
        else:
            ring_latex = f"\\mathbb{{Q}}[{vars_ltx}]"

        reduced_basis_out: list[dict[str, Any]] = []
        elimination_chain: list[dict[str, Any]] = []
        quotient_dim: int | str = "N/A (Non-polynomial)"
        is_inconsistent = False
        gb_exprs: list[sp.Expr] = []

        if all_polynomial:
            non_zero = [e for e in cleared_specialized_exprs if not sp.simplify(e).is_zero]
            if not non_zero:
                gb_exprs = [sp.Integer(0)]
                quotient_dim = "∞ (Identically zero — full ambient space)"
            else:
                try:
                    gb = sp.groebner(non_zero, *var_syms, order="lex", domain="QQ")
                except Exception:
                    # Fallback over EX if algebraic numbers like sqrt(2) or pi appear
                    gb = sp.groebner(non_zero, *var_syms, order="lex")
                gb_exprs = list(gb.exprs)

                if len(gb_exprs) == 1 and gb_exprs[0].is_Number and gb_exprs[0] != 0:
                    is_inconsistent = True
                    quotient_dim = 0

            for idx, g_expr in enumerate(gb_exprs, start=1):
                if g_expr == 0:
                    continue
                p_obj = g_expr.as_poly(*var_syms)
                if p_obj is not None:
                    lm_exp = p_obj.LM(order="lex")
                    lc_val = p_obj.LC(order="lex")
                    lt_expr = lc_val * sp.Monomial(lm_exp, var_syms).as_expr()
                    tot_deg = int(p_obj.total_degree())
                else:
                    lt_expr = g_expr
                    tot_deg = 0

                present_vars = [
                    nm for nm, sy in zip(ordered_var_names, var_syms) if sy in g_expr.free_symbols
                ]
                lead_var = present_vars[0] if present_vars else None

                if is_inconsistent:
                    dom_exp = "Contradictory equation 1 = 0: the system has NO solutions (even over ℂ)."
                    math_exp = "Unit ideal I = ⟨1⟩ = Q[x]; Hilbert's Nullstellensatz certifies V_ℂ(I) = ∅."
                else:
                    var_desc = ", ".join(
                        f"{v} ({symbols_map[v]['meaning']})" for v in present_vars
                    )
                    eliminated_here = [v for v in ordered_var_names if v not in present_vars]
                    elim_clause = (
                        f" after eliminating ({', '.join(eliminated_here)})"
                        if eliminated_here
                        else ""
                    )
                    dom_exp = f"Canonical reduced relation governing {var_desc}{elim_clause}."
                    math_exp = (
                        f"Monic lex Gröbner generator with leading term LT_lex = {lt_expr} "
                        f"(leading variable: {lead_var}, total degree: {tot_deg})."
                    )

                reduced_basis_out.append({
                    "index": idx,
                    "id": f"g{idx}",
                    "expr": str(g_expr),
                    "latex": sp.latex(g_expr),
                    "leading_term_str": str(lt_expr),
                    "leading_term_latex": sp.latex(lt_expr),
                    "leading_var": lead_var,
                    "total_degree": tot_deg,
                    "variables_present": present_vars,
                    "domain_explanation": dom_exp,
                    "math_explanation": math_exp,
                })

            # Build Elimination Ideal Chain I_0, I_1, ..., I_{n-1}
            for k in range(len(ordered_var_names)):
                elim_vars = ordered_var_names[:k]
                rem_vars = ordered_var_names[k:]
                elim_syms_set = set(var_syms[:k])
                rem_ltx = ", ".join(symbol_to_latex(v) for v in rem_vars)

                surviving = [
                    g for g in gb_exprs if g != 0 and not (g.free_symbols & elim_syms_set)
                ]
                elim_desc_vars = ", ".join(
                    f"{v} ({symbols_map[v]['meaning']})" for v in elim_vars
                )
                rem_desc_vars = ", ".join(
                    f"{v} ({symbols_map[v]['meaning']})" for v in rem_vars
                )

                elimination_chain.append({
                    "step": k,
                    "id": f"I_{k}",
                    "eliminated_variables": elim_vars,
                    "remaining_variables": rem_vars,
                    "ring_latex": f"I_{{{k}}} = I \\cap \\mathbb{{Q}}[{rem_ltx}]",
                    "generators": [str(g) for g in surviving],
                    "generators_latex": [f"{sp.latex(g)} = 0" for g in surviving] if surviving else ["0 = 0 \\; (\\text{unconstrained projection})"],
                    "domain_explanation": (
                        f"Full starting ideal over {rem_desc_vars}."
                        if k == 0
                        else (
                            f"Eliminates {elim_desc_vars} to express the exact induced constraint(s) on {rem_desc_vars}."
                            if surviving
                            else f"Eliminating {elim_desc_vars} leaves no algebraic restriction among ({', '.join(rem_vars)}) — they vary freely!"
                        )
                    ),
                    "geometric_meaning": (
                        f"Ambient variety V(I) ⊂ ℝ{_sup_int(len(ordered_var_names))}"
                        if k == 0
                        else f"Zariski closure of coordinate projection π_{k}(V(I)) onto ℝ{_sup_int(len(rem_vars))} ({', '.join(rem_vars)})"
                    ),
                })

            # Quotient dimension check (Macaulay finiteness criterion: pure power of EVERY variable in LM(G))
            if not is_inconsistent and gb_exprs and gb_exprs != [sp.Integer(0)]:
                lms = []
                for g in gb_exprs:
                    po = g.as_poly(*var_syms)
                    if po is not None:
                        lms.append(po.LM(order="lex"))
                zero_dim = len(lms) > 0 and all(
                    any(
                        lm[v_i] > 0 and all(lm[j] == 0 for j in range(len(var_syms)) if j != v_i)
                        for lm in lms
                    )
                    for v_i in range(len(var_syms))
                )
                if zero_dim:
                    # Count standard monomials under the staircase
                    max_deg = sum(max(lm[v_i] for lm in lms) for v_i in range(len(var_syms)))
                    count = 0
                    if max_deg <= 16 and len(var_syms) <= 5:
                        for exps in itertools.product(
                            *[
                                range(max(lm[v_i] for lm in lms if all(lm[j] == 0 for j in range(len(var_syms)) if j != v_i)) )
                                for v_i in range(len(var_syms))
                            ]
                        ):
                            if not any(all(e >= lme for e, lme in zip(exps, lm)) for lm in lms):
                                count += 1
                        quotient_dim = count
                    else:
                        quotient_dim = "Finite (0-dimensional ideal)"
                else:
                    quotient_dim = "∞ (Positive-dimensional curve / surface / manifold)"

        else:
            # Transcendental / Non-Polynomial Fallback: Symbolic Lexicographic Triangular Elimination
            current_eqs = list(cleared_specialized_exprs)
            elimination_chain.append({
                "step": 0,
                "id": "I_0",
                "eliminated_variables": [],
                "remaining_variables": ordered_var_names,
                "ring_latex": f"\\mathcal{{S}}_0({vars_ltx})",
                "generators": [str(e) for e in current_eqs],
                "generators_latex": [f"{sp.latex(e)} = 0" for e in current_eqs],
                "domain_explanation": "Starting non-polynomial system before symbolic variable isolation.",
                "geometric_meaning": f"Analytic zero locus in ℝ{_sup_int(len(ordered_var_names))}",
            })
            working = list(current_eqs)
            for k in range(1, len(ordered_var_names)):
                elim_sym = var_syms[k - 1]
                piv_idx = next((idx for idx, eq in enumerate(working) if elim_sym in eq.free_symbols), None)
                if piv_idx is not None and len(working) > 1:
                    try:
                        sol_vals = sp.solve(working[piv_idx], elim_sym)
                        if sol_vals:
                            sub_v = sol_vals[0]
                            working = [
                                sp.simplify(eq.subs(elim_sym, sub_v))
                                for idx, eq in enumerate(working)
                                if idx != piv_idx
                            ]
                    except Exception:
                        working = [eq for eq in working if elim_sym not in eq.free_symbols]
                else:
                    working = [eq for eq in working if elim_sym not in eq.free_symbols]

                rem_vars = ordered_var_names[k:]
                rem_ltx = ", ".join(symbol_to_latex(v) for v in rem_vars)
                elimination_chain.append({
                    "step": k,
                    "id": f"I_{k}",
                    "eliminated_variables": ordered_var_names[:k],
                    "remaining_variables": rem_vars,
                    "ring_latex": f"\\mathcal{{S}}_{{{k}}}({rem_ltx})",
                    "generators": [str(e) for e in working if e != 0],
                    "generators_latex": [f"{sp.latex(e)} = 0" for e in working if e != 0] or ["0 = 0 \\; (\\text{free variables})"],
                    "domain_explanation": f"Symbolic elimination of ({', '.join(ordered_var_names[:k])}) onto ({', '.join(rem_vars)}).",
                    "geometric_meaning": f"Projected analytic locus in ({', '.join(rem_vars)})",
                })

        # ------------------------------------------------------------------- #
        # Explicit Symbolic Isolation & Marginal Sensitivities
        # ------------------------------------------------------------------- #
        explicit_solutions = self._extract_explicit_solutions(
            gb_or_eqs=gb_exprs if (all_polynomial and gb_exprs) else cleared_specialized_exprs,
            symbolic_eqs=cleared_symbolic_exprs,
            var_syms=var_syms,
            ordered_var_names=ordered_var_names,
            param_values_float=param_values_float,
            symbols_map=symbols_map,
        )

        # ------------------------------------------------------------------- #
        # Real Witness Roots (for 0D or 1D systems, verified against Q != 0!)
        # ------------------------------------------------------------------- #
        real_roots, excluded_roots = self._find_real_witness_roots(
            eqs=gb_exprs if (all_polynomial and gb_exprs) else cleared_specialized_exprs,
            var_syms=var_syms,
            domain_guards=domain_guards,
            domain=domain,
            is_zero_dim=isinstance(quotient_dim, int) and quotient_dim > 0,
        )

        # Summarize real geometry clearly using exact Krull dimension for polynomial ideals
        n_v = len(ordered_var_names)
        if is_inconsistent:
            est_dim = -1
        elif all_polynomial and gb_exprs:
            est_dim = max(0, _compute_krull_dim(gb_exprs, var_syms))
        else:
            n_eqs_nz = len([g for g in cleared_specialized_exprs if g != 0])
            est_dim = max(0, n_v - n_eqs_nz)
        r_space = f"ℝ{_sup_int(n_v)}"
        if is_inconsistent:
            geom_summary = "Empty Set ∅ (Inconsistent equation system)"
        elif isinstance(quotient_dim, int):
            geom_summary = f"0D Discrete Point Set ({len(real_roots)} real witness root(s) in domain; {quotient_dim} complex root(s) w/ multiplicity)"
        elif est_dim == 1:
            geom_summary = f"1D Algebraic/Analytic Curve in {r_space}"
        elif est_dim == 2:
            geom_summary = f"2D Surface Manifold in {r_space}"
        else:
            geom_summary = f"{est_dim}D Manifold embedded in {r_space}"

        return {
            "is_polynomial_ideal": all_polynomial,
            "is_inconsistent": is_inconsistent,
            "ordered_variables": ordered_var_names,
            "ordering_str": ordering_str,
            "ordering_latex": ordering_latex,
            "ring_latex": ring_latex,
            "reduced_groebner_basis": reduced_basis_out,
            "elimination_chain": elimination_chain,
            "explicit_solutions": explicit_solutions,
            "quotient_dimension": quotient_dim,
            "estimated_manifold_dim": -1 if is_inconsistent else (0 if isinstance(quotient_dim, int) else est_dim),
            "geometry_summary": geom_summary,
            "real_roots": real_roots,
            "excluded_by_domain_guards": excluded_roots,
        }

    def _extract_explicit_solutions(
        self,
        gb_or_eqs: list[sp.Expr],
        symbolic_eqs: list[sp.Expr],
        var_syms: list[sp.Symbol],
        ordered_var_names: list[str],
        param_values_float: dict[str, float],
        symbols_map: dict[str, dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Attempt to isolate leading variables in triangular order (both symbolically with
        parameters and specialized) and compute exact partial derivatives ∂v_i / ∂s.
        """
        solutions: list[dict[str, Any]] = []
        baseline_subs: dict[sp.Symbol, float] = {
            sp.Symbol(nm, real=True): float(meta.get("value", 1.0))
            for nm, meta in symbols_map.items()
        }

        # First try symbolic linear/algebraic solve for the top m variables if m < n
        solved_map_sym: dict[sp.Symbol, sp.Expr] = {}
        m_eqs = len(symbolic_eqs)
        if 1 <= m_eqs <= len(var_syms):
            # Try solving for the FIRST m_eqs variables in lex order (eliminated + leading surface var)
            target_count = min(m_eqs, max(1, len(var_syms) - 1)) if len(var_syms) > 1 else 1
            targets = var_syms[:target_count]
            try:
                lin_sol = sp.solve(symbolic_eqs, targets, dict=True)
                if lin_sol and len(lin_sol) == 1:
                    solved_map_sym.update(lin_sol[0])
            except Exception:
                pass

            # Fallback for single equation linear in a later variable (e.g. z = f(x, y) under lex(x > y > z))
            if not solved_map_sym and m_eqs == 1:
                eq0 = symbolic_eqs[0]
                for sy in reversed(var_syms):
                    po = eq0.as_poly(sy)
                    if po is not None and po.degree() == 1:
                        try:
                            s1 = sp.solve(eq0, sy)
                            if len(s1) == 1:
                                solved_map_sym[sy] = s1[0]
                                break
                        except Exception:
                            pass

        # Also extract from individual triangularized Gröbner generators
        for g in reversed(gb_or_eqs):
            if g == 0 or g.is_Number:
                continue
            present = [sy for sy in var_syms if sy in g.free_symbols]
            if not present:
                continue
            lead_sym = present[0]
            if lead_sym in solved_map_sym:
                continue
            # Only solve single-valued / linear or simple explicit forms cleanly
            deg_lead = sp.Poly(g, lead_sym).degree() if g.as_poly(lead_sym) is not None else 1
            if deg_lead == 1:
                try:
                    s_list = sp.solve(g, lead_sym)
                    if len(s_list) == 1:
                        solved_map_sym[lead_sym] = s_list[0]
                except Exception:
                    pass

        # Format solutions in lex priority order
        for nm, sy in zip(ordered_var_names, var_syms):
            if sy not in solved_map_sym:
                continue
            rhs_expr = sp.simplify(solved_map_sym[sy])
            # Substitute any intermediate solved variables that still appear on RHS
            for other_sy, other_rhs in solved_map_sym.items():
                if other_sy != sy and other_sy in rhs_expr.free_symbols:
                    rhs_expr = sp.simplify(rhs_expr.subs(other_sy, other_rhs))

            dep_names = [
                s_nm for s_nm in symbols_map
                if sp.Symbol(s_nm, real=True) in rhs_expr.free_symbols
            ]
            sensitivities: dict[str, dict[str, Any]] = {}
            for d_nm in dep_names:
                d_sy = sp.Symbol(d_nm, real=True)
                try:
                    d_expr = sp.simplify(sp.diff(rhs_expr, d_sy))
                    num_val = float(d_expr.subs(baseline_subs))
                    direction = (
                        "positive / amplifying effect"
                        if num_val > 1e-9
                        else ("negative / inverse drag" if num_val < -1e-9 else "flat / locally stationary")
                    )
                    sensitivities[d_nm] = {
                        "expr": str(d_expr),
                        "latex": sp.latex(d_expr),
                        "numeric": round(num_val, 6),
                        "direction": direction,
                    }
                except Exception:
                    pass

            target_m = symbols_map.get(nm, {}).get("meaning", nm)
            dep_m_str = ", ".join(f"{d} ({symbols_map[d]['meaning']})" for d in dep_names)
            solutions.append({
                "target": nm,
                "target_latex": symbol_to_latex(nm),
                "expr": str(rhs_expr),
                "latex": f"{symbol_to_latex(nm)} = {sp.latex(rhs_expr)}",
                "depends_on": dep_names,
                "sensitivities": sensitivities,
                "domain_explanation": (
                    f"Determines {target_m} ({nm}) directly as a closed-form function of {dep_m_str}."
                    if dep_names
                    else f"Pins {target_m} ({nm}) to the exact constant {rhs_expr}."
                ),
            })

        return solutions

    def _find_real_witness_roots(
        self,
        eqs: list[sp.Expr],
        var_syms: list[sp.Symbol],
        domain_guards: list[dict[str, Any]],
        domain: tuple[float, float],
        is_zero_dim: bool,
    ) -> tuple[list[list[float]], list[list[float]]]:
        """Find real witness points for 1D or 0D systems and filter against Q(x) != 0 guards."""
        real_pts: list[list[float]] = []
        excluded_pts: list[list[float]] = []
        non_zero = [e for e in eqs if e != 0]
        if not non_zero:
            return real_pts, excluded_pts

        guard_exprs = [
            g["sympy_expr"]
            for g in domain_guards
            if "sympy_expr" in g
        ]

        def _check_and_store(pt_floats: list[float]) -> None:
            subs_d = {sy: val for sy, val in zip(var_syms, pt_floats)}
            # Check denominator guards Q != 0
            for ge in guard_exprs:
                try:
                    if abs(float(ge.subs(subs_d))) < 1e-7:
                        rounded_ex = [round(v, 4) for v in pt_floats]
                        if rounded_ex not in excluded_pts:
                            excluded_pts.append(rounded_ex)
                        return
                except Exception:
                    pass
            rounded = [round(v, 4) for v in pt_floats]
            if rounded not in real_pts:
                real_pts.append(rounded)

        if len(var_syms) == 1 and len(non_zero) == 1:
            v0 = var_syms[0]
            po = non_zero[0].as_poly(v0)
            if po is not None:
                try:
                    for r in sp.real_roots(po):
                        fv = float(r.evalf())
                        if domain[0] - 1e-6 <= fv <= domain[1] + 1e-6:
                            _check_and_store([fv])
                except Exception:
                    pass
        elif is_zero_dim and len(var_syms) <= 3:
            try:
                sols = sp.solve(non_zero, var_syms, dict=True)
                for s in sols:
                    if all(sy in s for sy in var_syms):
                        vals_c = [complex(s[sy].evalf()) for sy in var_syms]
                        if all(abs(vc.imag) < 1e-7 for vc in vals_c):
                            _check_and_store([vc.real for vc in vals_c])
            except Exception:
                pass

        return real_pts[:16], excluded_pts[:8]

    # ----------------------------------------------------------------------- #
    # Internal: Critical Mathematician Audit
    # ----------------------------------------------------------------------- #
    def _build_critical_audit(
        self,
        cleared_specialized_exprs: list[sp.Expr],
        var_syms: list[sp.Symbol],
        ordered_var_names: list[str],
        param_configs: list[dict[str, Any]],
        all_polynomial: bool,
        non_poly_reasons: list[str],
        rat_conversions: list[str],
        domain_guards: list[dict[str, Any]],
        lex_desc: dict[str, Any],
    ) -> dict[str, Any]:
        m = len(cleared_specialized_exprs)
        n = len(var_syms)

        if not all_polynomial:
            alg_class = "Transcendental / Non-Polynomial System"
        elif domain_guards:
            alg_class = "Rational Algebraic System (Cleared to Q[x] with Q ≠ 0 Guards)"
        else:
            alg_class = "Exact Multivariate Polynomial System over Q"

        if m < n:
            balance = (
                f"Underdetermined ({m} equation(s) in {n} active variable(s)): "
                f"generically defines a {n - m}D continuum manifold rather than isolated points."
            )
        elif m == n:
            balance = (
                f"Square system ({m} equation(s) in {n} variable(s)): "
                f"generically 0-dimensional (isolated intersection roots) unless equations are algebraically dependent."
            )
        else:
            balance = (
                f"Overdetermined ({m} equations > {n} variables): "
                f"generically inconsistent unless redundant syzygies exist in the ideal."
            )

        # Jacobian & Singularity Audit
        jacobian_summary = "Smooth manifold check computed via symbolic Jacobian matrix J_F."
        singular_points_hint: list[str] = []
        try:
            J = sp.Matrix([[sp.diff(f, v) for v in var_syms] for f in cleared_specialized_exprs])
            # Check origin and witness roots or symbolic gradient vanishing for 1 hypersurface
            if m == 1 and all_polynomial and n <= 4:
                f0 = cleared_specialized_exprs[0]
                grad_eqs = [f0] + [sp.diff(f0, v) for v in var_syms]
                # Quick test at origin first
                zero_sub = {v: 0 for v in var_syms}
                if all(sp.simplify(ge.subs(zero_sub)) == 0 for ge in grad_eqs):
                    singular_points_hint.append(
                        f"Origin ({', '.join('0' for _ in var_syms)}) is a singular point (F = 0 and ∇F = 0 vanish simultaneously — tangent plane degenerates!)."
                    )
                elif n <= 3:
                    try:
                        sing_sols = sp.solve(grad_eqs, var_syms, dict=True)
                        for ss in sing_sols[:2]:
                            if all(v in ss and ss[v].is_real for v in var_syms):
                                coords = ", ".join(f"{float(ss[v]):.3g}" for v in var_syms)
                                singular_points_hint.append(f"Singular locus detected at ({coords}) where F = 0 and ∇F = 0.")
                    except Exception:
                        pass
                if not singular_points_hint:
                    jacobian_summary = "No isolated real singularities detected on primary checks (∇F ≠ 0 along smooth sheets)."
                else:
                    jacobian_summary = " ".join(singular_points_hint)
            else:
                gen_rank = min(m, n)
                jacobian_summary = (
                    f"Symbolic Jacobian J has shape {m}×{n} (maximal possible rank = {gen_rank}). "
                    f"Smooth {max(0, n - gen_rank)}D manifold wherever rank(J) = {gen_rank}."
                )
        except Exception:
            pass

        # Real vs Complex critique
        q_dim = lex_desc.get("quotient_dimension")
        n_real = len(lex_desc.get("real_roots", []))
        if lex_desc.get("is_inconsistent"):
            r_vs_c = "System is algebraically inconsistent (1 ∈ I): both V_ℂ(I) and V_ℝ(I) are strictly empty."
        elif isinstance(q_dim, int):
            r_vs_c = (
                f"Macaulay quotient dim_Q(Q[x]/I) = {q_dim} counts complex roots WITH multiplicity, "
                f"whereas {n_real} distinct real solution(s) lie inside your real viewport."
            )
        else:
            r_vs_c = (
                "Positive-dimensional ideal: Gröbner elimination computes the Zariski closure over ℂ; "
                "GeoGebra 3D & Plotly render the real locus V_ℝ(I) = V_ℂ(I) ∩ ℝⁿ."
            )

        notes: list[str] = []
        if rat_conversions:
            notes.append(
                f"Exact Q-Rationalization: Converted floating coefficients ({', '.join(rat_conversions[:5])}) to exact rationals so Buchberger S-polynomial division has zero numerical rounding error."
            )
        if param_configs and all_polynomial:
            p_spec = ", ".join(f"{p['name']}={p['value']:g}" for p in param_configs)
            notes.append(
                f"Parameter Specialization Notice: Reduced Gröbner basis computed at ({p_spec}). By Montes' Comprehensive Gröbner Systems theorem, leading monomials can jump at resonant parameter values where leading coefficients vanish."
            )
        if domain_guards:
            notes.append(
                "Rational Denominator Guard: Excluded "
                + ", ".join(g["expr"] + " = 0" for g in domain_guards)
                + (
                    f" (filtered {len(lex_desc['excluded_by_domain_guards'])} spurious root(s)!)."
                    if lex_desc.get("excluded_by_domain_guards")
                    else " from the solution variety."
                )
            )
        if non_poly_reasons:
            notes.extend(non_poly_reasons)
        if singular_points_hint:
            notes.extend(singular_points_hint)

        # Strip non-JSON-serializable sympy_expr helper before returning
        clean_guards = [
            {k: v for k, v in g.items() if k != "sympy_expr"}
            for g in domain_guards
        ]

        return {
            "algebraic_class": alg_class,
            "exact_rationalization_applied": all_polynomial,
            "rational_conversions": rat_conversions,
            "domain_guards": clean_guards,
            "structural_balance": balance,
            "jacobian_summary": jacobian_summary,
            "real_vs_complex_note": r_vs_c,
            "mathematician_notes": notes,
        }

    # ----------------------------------------------------------------------- #
    # Internal: Dual Visualization Builder (GeoGebra 3D + Plotly)
    # ----------------------------------------------------------------------- #
    def _choose_axes_mapping(
        self,
        ordered_var_names: list[str],
        lex_desc: dict[str, Any],
        axis_vars: list[str] | None,
    ) -> tuple[dict[str, str | None], list[str], list[str]]:
        """
        Choose up to 3 variables mapped to GeoGebra/3D axes (x, y, z), plus any
        remaining uneliminated variables that need cross-section slice values.
        """
        valid_override = (
            [v for v in axis_vars if v in ordered_var_names][:3]
            if axis_vars
            else []
        )

        if valid_override:
            chosen = valid_override
        elif len(ordered_var_names) <= 3:
            # Keep natural (x, y, z) alignment when standard names are used
            if set(ordered_var_names) <= {"x", "y", "z"}:
                chosen = [c for c in ["x", "y", "z"] if c in ordered_var_names]
            elif len(ordered_var_names) == 3:
                # Put independent (later in lex) on x, y and leading (first in lex) on z!
                chosen = [ordered_var_names[1], ordered_var_names[2], ordered_var_names[0]]
            elif len(ordered_var_names) == 2:
                # If lex(y > x) or lex(Y > E), put independent second var on x, leading first var on y
                chosen = [ordered_var_names[1], ordered_var_names[0]]
            else:
                chosen = list(ordered_var_names)
        else:
            # N > 3 variables: lex eliminates the earliest variables! Project onto the LAST 3 variables in lex order,
            # putting the last 2 (most independent) on (x, y) and the 3rd-from-last (dependent surface height) on z!
            tail3 = ordered_var_names[-3:]
            chosen = [tail3[1], tail3[2], tail3[0]]

        axes_map: dict[str, str | None] = {
            "x": chosen[0] if len(chosen) >= 1 else None,
            "y": chosen[1] if len(chosen) >= 2 else None,
            "z": chosen[2] if len(chosen) >= 3 else None,
        }

        # Which variables are NOT on the axes and NOT already eliminated in the projected equations?
        eliminated_count = max(0, len(ordered_var_names) - 3)
        extra_slice_vars = [
            v for v in ordered_var_names
            if v not in chosen
        ]
        return axes_map, chosen, extra_slice_vars

    def _build_visualization(
        self,
        cleared_specialized_exprs: list[sp.Expr],
        lex_desc: dict[str, Any],
        var_syms: list[sp.Symbol],
        ordered_var_names: list[str],
        param_configs: list[dict[str, Any]],
        symbols_map: dict[str, dict[str, Any]],
        axis_vars: list[str] | None,
        slice_values: dict[str, float] | None,
        domain: tuple[float, float],
        resolution: int,
    ) -> dict[str, Any]:
        axes_map, chosen_vars, non_axis_vars = self._choose_axes_mapping(
            ordered_var_names, lex_desc, axis_vars
        )
        d_min, d_max = domain
        slices_in = slice_values or {}

        # Select equations to visualize in the chosen viewport!
        # Critical mathematical insight:
        # If N_vars > 3 and lex elimination produced non-empty generators in the chosen 3 variables,
        # plot those exact eliminated generators! Otherwise substitute slice_values for non-axis vars.
        chosen_syms_set = {sp.Symbol(v, real=True) for v in chosen_vars}
        sym_locals_all = {nm: sp.Symbol(nm, real=True) for nm in symbols_map}
        if "lambda" in sym_locals_all:
            sym_locals_all["__sym_lambda__"] = sym_locals_all["lambda"]
        gb_basis_raw = [
            sp.sympify(re.sub(r"\blambda\b", "__sym_lambda__", g["expr"]), locals=sym_locals_all)
            for g in lex_desc.get("reduced_groebner_basis", [])
        ]

        # Check if elimination ideal onto chosen_vars is non-empty!
        elim_onto_chosen = [
            e for e in gb_basis_raw
            if e != 0 and e.free_symbols <= chosen_syms_set and len(e.free_symbols) > 0
        ]

        used_elimination_projection = False
        active_slice_values: dict[str, float] = {}

        if len(ordered_var_names) > len(chosen_vars) and elim_onto_chosen:
            plot_exprs = elim_onto_chosen
            used_elimination_projection = True
        else:
            # Substitute slice values for any non-axis variables that still appear
            subs_slice: dict[sp.Symbol, sp.Rational] = {}
            for nv in non_axis_vars:
                val = float(slices_in.get(nv, symbols_map[nv].get("value", 0.0)))
                active_slice_values[nv] = val
                subs_slice[sp.Symbol(nv, real=True)] = sp.Rational(format(val, ".12g"))
            plot_exprs = [
                sp.simplify(e.xreplace(subs_slice))
                for e in cleared_specialized_exprs
                if sp.simplify(e.xreplace(subs_slice)) != 0
            ]

        # Build Plotly Numerical Grid Payload FIRST (1D / 2D / 3D) so we can derive exact scene bounds
        plotly_payload = self._sample_plotly_viewport(
            plot_exprs=plot_exprs,
            chosen_vars=chosen_vars,
            axes_map=axes_map,
            symbols_map=symbols_map,
            lex_desc=lex_desc,
            domain=(d_min, d_max),
            resolution=resolution,
        )

        # Compute auto-framed 3D/2D bounding box for immediate GeoGebra visualization
        scene_bounds = self._compute_scene_bounds(plotly_payload, (d_min, d_max))

        # Build GeoGebra 3D Commands (AST-safe mapping onto GeoGebra x, y, z with bounded Surfaces/Curves)
        ggb_payload = self._compile_geogebra_commands(
            plot_exprs=plot_exprs,
            axes_map=axes_map,
            chosen_vars=chosen_vars,
            param_configs=param_configs,
            symbols_map=symbols_map,
            lex_desc=lex_desc,
            domain=(d_min, d_max),
            scene_bounds=scene_bounds,
            used_elimination_projection=used_elimination_projection,
        )

        return {
            "chosen_axes_variables": chosen_vars,
            "non_axis_variables": non_axis_vars,
            "active_slice_values": active_slice_values,
            "used_elimination_projection": used_elimination_projection,
            "plotted_equations_latex": [f"{sp.latex(e)} = 0" for e in plot_exprs],
            "geogebra": ggb_payload,
            "plotly": plotly_payload,
        }

    def _compute_scene_bounds(
        self,
        plotly_payload: dict[str, Any],
        domain: tuple[float, float],
    ) -> dict[str, float]:
        """Compute clean auto-framed bounding box {xmin, xmax, ymin, ymax, zmin, zmax} from sampled geometry."""
        d_min, d_max = float(domain[0]), float(domain[1])

        def _pad_range(lo: float, hi: float, pad_frac: float = 0.1) -> tuple[float, float]:
            if not (math.isfinite(lo) and math.isfinite(hi)):
                return d_min, d_max
            if lo > hi:
                lo, hi = hi, lo
            span = hi - lo
            if span < 1e-3:
                return lo - 2.0, hi + 2.0
            pad = max(span * pad_frac, 0.35)
            return lo - pad, hi + pad

        mode = plotly_payload.get("mode", "3D")
        roots = plotly_payload.get("roots") or []

        if mode == "1D":
            x_lo, x_hi = d_min, d_max
            y_vals: list[float] = [0.0]
            for c in plotly_payload.get("curves") or []:
                for v in c.get("y") or []:
                    if isinstance(v, (int, float)) and math.isfinite(v) and abs(v) < 5000:
                        y_vals.append(float(v))
            for r in roots:
                if len(r) >= 1 and math.isfinite(r[0]):
                    x_lo = min(x_lo, float(r[0]))
                    x_hi = max(x_hi, float(r[0]))
            arr_y = np.array(y_vals, dtype=float)
            y_lo = float(np.percentile(arr_y, 5)) if len(arr_y) > 4 else float(np.min(arr_y))
            y_hi = float(np.percentile(arr_y, 95)) if len(arr_y) > 4 else float(np.max(arr_y))
            x_lo, x_hi = _pad_range(x_lo, x_hi, 0.1)
            y_lo, y_hi = _pad_range(min(y_lo, 0.0), max(y_hi, 0.0), 0.12)
            return {
                "xmin": round(x_lo, 4),
                "xmax": round(x_hi, 4),
                "ymin": round(y_lo, 4),
                "ymax": round(y_hi, 4),
                "zmin": -3.0,
                "zmax": 3.0,
            }

        if mode == "2D":
            x_lo, x_hi = d_min, d_max
            y_lo, y_hi = d_min, d_max
            for r in roots:
                if len(r) >= 2 and math.isfinite(r[0]) and math.isfinite(r[1]):
                    x_lo = min(x_lo, float(r[0]))
                    x_hi = max(x_hi, float(r[0]))
                    y_lo = min(y_lo, float(r[1]))
                    y_hi = max(y_hi, float(r[1]))
            x_lo, x_hi = _pad_range(x_lo, x_hi, 0.1)
            y_lo, y_hi = _pad_range(y_lo, y_hi, 0.1)
            z_lo, z_hi = _pad_range(d_min, d_max, 0.1)
            return {
                "xmin": round(x_lo, 4),
                "xmax": round(x_hi, 4),
                "ymin": round(y_lo, 4),
                "ymax": round(y_hi, 4),
                "zmin": round(z_lo, 4),
                "zmax": round(z_hi, 4),
            }

        # 3D mode
        x_lo, x_hi = d_min, d_max
        y_lo, y_hi = d_min, d_max
        surfaces = plotly_payload.get("surfaces") or []
        has_iso = any(s.get("kind") == "isosurface" for s in surfaces)

        explicit_z_vals: list[float] = []
        for s in surfaces:
            if s.get("kind") == "explicit_surface" and s.get("surface"):
                z_grid = s["surface"].get("z") or []
                for row in z_grid:
                    for v in row:
                        if isinstance(v, (int, float)) and math.isfinite(v) and abs(v) < 5000:
                            explicit_z_vals.append(float(v))

        curve = plotly_payload.get("space_curve")
        curve_x: list[float] = []
        curve_y: list[float] = []
        curve_z: list[float] = []
        if curve:
            for cx, cy, cz in zip(curve.get("x") or [], curve.get("y") or [], curve.get("z") or []):
                if all(isinstance(v, (int, float)) and math.isfinite(v) and abs(v) < 5000 for v in (cx, cy, cz)):
                    curve_x.append(float(cx))
                    curve_y.append(float(cy))
                    curve_z.append(float(cz))

        root_x = [float(r[0]) for r in roots if len(r) >= 3 and all(math.isfinite(v) for v in r[:3])]
        root_y = [float(r[1]) for r in roots if len(r) >= 3 and all(math.isfinite(v) for v in r[:3])]
        root_z = [float(r[2]) for r in roots if len(r) >= 3 and all(math.isfinite(v) for v in r[:3])]

        if curve_x:
            x_lo = min(x_lo, min(curve_x))
            x_hi = max(x_hi, max(curve_x))
        if curve_y:
            y_lo = min(y_lo, min(curve_y))
            y_hi = max(y_hi, max(curve_y))
        if root_x:
            x_lo = min(x_lo, min(root_x))
            x_hi = max(x_hi, max(root_x))
        if root_y:
            y_lo = min(y_lo, min(root_y))
            y_hi = max(y_hi, max(root_y))

        if explicit_z_vals and not has_iso:
            arr_z = np.array(explicit_z_vals, dtype=float)
            raw_min, raw_max = float(np.min(arr_z)), float(np.max(arr_z))
            if raw_max - raw_min > 500:
                z_lo = float(np.percentile(arr_z, 2))
                z_hi = float(np.percentile(arr_z, 98))
            else:
                z_lo, z_hi = raw_min, raw_max
        else:
            z_lo, z_hi = d_min, d_max

        if curve_z:
            z_lo = min(z_lo, min(curve_z))
            z_hi = max(z_hi, max(curve_z))
        if root_z:
            z_lo = min(z_lo, min(root_z))
            z_hi = max(z_hi, max(root_z))

        x_lo, x_hi = _pad_range(x_lo, x_hi, 0.1)
        y_lo, y_hi = _pad_range(y_lo, y_hi, 0.1)
        z_lo, z_hi = _pad_range(z_lo, z_hi, 0.1)

        return {
            "xmin": round(x_lo, 4),
            "xmax": round(x_hi, 4),
            "ymin": round(y_lo, 4),
            "ymax": round(y_hi, 4),
            "zmin": round(z_lo, 4),
            "zmax": round(z_hi, 4),
        }

    def _compile_geogebra_commands(
        self,
        plot_exprs: list[sp.Expr],
        axes_map: dict[str, str | None],
        chosen_vars: list[str],
        param_configs: list[dict[str, Any]],
        symbols_map: dict[str, dict[str, Any]],
        lex_desc: dict[str, Any],
        domain: tuple[float, float],
        scene_bounds: dict[str, float],
        used_elimination_projection: bool,
    ) -> dict[str, Any]:
        ggb_x, ggb_y, ggb_z = sp.Symbol("x"), sp.Symbol("y"), sp.Symbol("z")
        ggb_u, ggb_v = sp.Symbol("u"), sp.Symbol("v")
        ast_map: dict[sp.Symbol, sp.Symbol] = {}
        if axes_map["x"]:
            ast_map[sp.Symbol(axes_map["x"], real=True)] = ggb_x
        if axes_map["y"]:
            ast_map[sp.Symbol(axes_map["y"], real=True)] = ggb_y
        if axes_map["z"]:
            ast_map[sp.Symbol(axes_map["z"], real=True)] = ggb_z

        d_min, d_max = float(domain[0]), float(domain[1])
        z_lo = float(scene_bounds.get("zmin", d_min))
        z_hi = float(scene_bounds.get("zmax", d_max))
        y_lo = float(scene_bounds.get("ymin", d_min))
        y_hi = float(scene_bounds.get("ymax", d_max))

        commands: list[dict[str, Any]] = []
        colors = [
            (37, 99, 235),    # Cobalt Blue
            (16, 185, 129),   # Emerald
            (236, 72, 153),   # Rose
            (245, 158, 11),   # Amber
        ]

        def _fmt_num(val: float) -> str:
            return f"{round(float(val), 4):g}"

        def _try_whitney_parametrization(mapped_expr: sp.Expr) -> tuple[str, str] | None:
            """Detect smooth ruled Whitney-umbrella surfaces A*x^2 + B*y^2*z = 0 (or swapped x/y)."""
            poly_all = mapped_expr.as_poly(ggb_x, ggb_y, ggb_z)
            if poly_all is None or poly_all.total_degree() != 3:
                return None
            terms = poly_all.as_dict()
            if len(terms) != 2:
                return None
            # Case 1: c1*x^2 + c2*y^2*z = 0 -> x = u*v, y = v, z = (-c1/c2)*u^2
            if (2, 0, 0) in terms and (0, 2, 1) in terms:
                k = float(-terms[(2, 0, 0)] / terms[(0, 2, 1)])
                if abs(k) > 1e-9:
                    u_lim = math.sqrt(max(abs(d_min), abs(d_max), 1.0) / abs(k))
                    k_expr = sp.Integer(round(k)) if abs(k - round(k)) < 1e-9 else sp.Float(round(k, 6))
                    z_u = _sympy_to_geogebra(k_expr * ggb_u**2)
                    surf = f"Surface(u*v, v, {z_u}, u, {_fmt_num(-u_lim)}, {_fmt_num(u_lim)}, v, {_fmt_num(d_min)}, {_fmt_num(d_max)})"
                    handle = f"Curve(0, 0, t, t, {_fmt_num(d_min)}, {_fmt_num(d_max)})"
                    return surf, handle
            # Case 2: c1*y^2 + c2*x^2*z = 0 -> y = u*v, x = v, z = (-c1/c2)*u^2
            if (0, 2, 0) in terms and (2, 0, 1) in terms:
                k = float(-terms[(0, 2, 0)] / terms[(2, 0, 1)])
                if abs(k) > 1e-9:
                    u_lim = math.sqrt(max(abs(d_min), abs(d_max), 1.0) / abs(k))
                    k_expr = sp.Integer(round(k)) if abs(k - round(k)) < 1e-9 else sp.Float(round(k, 6))
                    z_u = _sympy_to_geogebra(k_expr * ggb_u**2)
                    surf = f"Surface(v, u*v, {z_u}, u, {_fmt_num(-u_lim)}, {_fmt_num(u_lim)}, v, {_fmt_num(d_min)}, {_fmt_num(d_max)})"
                    handle = f"Curve(0, 0, t, t, {_fmt_num(d_min)}, {_fmt_num(d_max)})"
                    return surf, handle
            return None

        object_names: list[str] = []
        multi_surface = len(plot_exprs) > 1

        for idx, expr in enumerate(plot_exprs, start=1):
            mapped = expr.xreplace(ast_map)
            obj_name = f"eq{idx}"
            surf_name = f"Surface{idx}"
            col = colors[(idx - 1) % len(colors)]

            emitted_commands: list[dict[str, Any]] = []
            poly_all = mapped.as_poly(ggb_x, ggb_y, ggb_z)
            is_linear_plane_3d = (
                bool(axes_map["z"])
                and poly_all is not None
                and poly_all.total_degree() == 1
            )

            if axes_map["z"] and ggb_z in mapped.free_symbols:
                po_z = mapped.as_poly(ggb_z)
                if po_z is not None and po_z.degree() == 1 and _is_nonvanishing_coeff(po_z.LC()):
                    try:
                        z_sol = sp.solve(mapped, ggb_z)
                        if len(z_sol) == 1:
                            rhs_expr = z_sol[0]
                            rhs_ggb = _sympy_to_geogebra(rhs_expr)
                            rhs_uv = _sympy_to_geogebra(rhs_expr.xreplace({ggb_x: ggb_u, ggb_y: ggb_v}))

                            # If 2+ equations and this is a linear plane, keep Plane syntax so IntersectPath(quadric, plane) works natively!
                            if is_linear_plane_3d and multi_surface:
                                helper_cmd = f"{obj_name}: {_sympy_to_geogebra(mapped)} = 0"
                            else:
                                helper_cmd = f"{obj_name}(x, y) = {rhs_ggb}"

                            emitted_commands.append({
                                "name": obj_name,
                                "command": helper_cmd,
                                "color": list(col),
                                "kind": "manifold",
                                "opacity": 0.45 if multi_surface else 0.72,
                            })
                            # Bounded Surface patch immediately framed on [d_min, d_max]
                            v_start = y_lo if (ggb_y not in rhs_expr.free_symbols) else d_min
                            v_end = y_hi if (ggb_y not in rhs_expr.free_symbols) else d_max
                            surf_cmd = (
                                f"{surf_name} = Surface(u, v, {rhs_uv}, "
                                f"u, {_fmt_num(d_min)}, {_fmt_num(d_max)}, "
                                f"v, {_fmt_num(v_start)}, {_fmt_num(v_end)})"
                            )
                            emitted_commands.append({
                                "name": surf_name,
                                "command": surf_cmd,
                                "color": list(col),
                                "kind": "bounded_surface",
                                "hide_helper": obj_name,
                                "opacity": 0.55 if multi_surface else 0.78,
                            })
                    except Exception:
                        pass
                else:
                    # Check smooth Whitney-umbrella parametrization when z has a singular denominator (e.g. x^2 - y^2*z = 0)
                    whitney = _try_whitney_parametrization(mapped)
                    if whitney is not None:
                        surf_expr_str, handle_str = whitney
                        emitted_commands.append({
                            "name": surf_name,
                            "command": f"{surf_name} = {surf_expr_str}",
                            "color": list(col),
                            "kind": "bounded_surface",
                            "opacity": 0.78,
                        })
                        emitted_commands.append({
                            "name": f"Handle{idx}",
                            "command": f"Handle{idx} = {handle_str}",
                            "color": [245, 158, 11],
                            "kind": "intersection_curve",
                        })
                        object_names.append(surf_name)
                        commands.extend(emitted_commands)
                        continue

            elif axes_map["z"] and ggb_z not in mapped.free_symbols:
                # Vertical cylinder or vertical plane in 3D (e.g., y - x^2 = 0 or x - y = 0)
                po_y = mapped.as_poly(ggb_y)
                po_x = mapped.as_poly(ggb_x)
                surf_patch = None
                if po_y is not None and po_y.degree() == 1 and po_y.LC().is_number:
                    try:
                        y_sol = sp.solve(mapped, ggb_y)
                        if len(y_sol) == 1:
                            y_u = _sympy_to_geogebra(y_sol[0].xreplace({ggb_x: ggb_u}))
                            surf_patch = f"{surf_name} = Surface(u, {y_u}, v, u, {_fmt_num(d_min)}, {_fmt_num(d_max)}, v, {_fmt_num(z_lo)}, {_fmt_num(z_hi)})"
                    except Exception:
                        pass
                elif po_x is not None and po_x.degree() == 1 and po_x.LC().is_number:
                    try:
                        x_sol = sp.solve(mapped, ggb_x)
                        if len(x_sol) == 1:
                            x_u = _sympy_to_geogebra(x_sol[0].xreplace({ggb_y: ggb_u}))
                            surf_patch = f"{surf_name} = Surface({x_u}, u, v, u, {_fmt_num(d_min)}, {_fmt_num(d_max)}, v, {_fmt_num(z_lo)}, {_fmt_num(z_hi)})"
                    except Exception:
                        pass

                emitted_commands.append({
                    "name": obj_name,
                    "command": f"{obj_name}: {_sympy_to_geogebra(mapped)} = 0",
                    "color": list(col),
                    "kind": "manifold",
                    "opacity": 0.45 if multi_surface else 0.72,
                })
                if surf_patch:
                    emitted_commands.append({
                        "name": surf_name,
                        "command": surf_patch,
                        "color": list(col),
                        "kind": "bounded_surface",
                        "hide_helper": obj_name,
                        "opacity": 0.50 if multi_surface else 0.72,
                    })

            elif len(chosen_vars) == 1 and ggb_x in mapped.free_symbols:
                # 1D polynomial/function f(x) = 0 -> plot y = f(x) curve so roots are visible on x-axis
                f_x = _sympy_to_geogebra(mapped)
                f_t = _sympy_to_geogebra(mapped.xreplace({ggb_x: sp.Symbol("t")}))
                emitted_commands.append({
                    "name": obj_name,
                    "command": f"{obj_name}(x) = {f_x}",
                    "color": list(col),
                    "kind": "manifold",
                })
                emitted_commands.append({
                    "name": f"Curve{idx}",
                    "command": f"Curve{idx} = Curve(t, {f_t}, 0, t, {_fmt_num(d_min)}, {_fmt_num(d_max)})",
                    "color": list(col),
                    "kind": "planar_curve",
                    "only_in_3d": True,
                    "hide_helper": obj_name,
                })

            elif not axes_map["z"] and len(chosen_vars) == 2:
                # 2D curve F(x, y) = 0: keep eq_k for 2D Graphing mode, and project cleanly onto xOyPlane in 3D mode (no foggy cylinders!)
                emitted_commands.append({
                    "name": obj_name,
                    "command": f"{obj_name}: {_sympy_to_geogebra(mapped)} = 0",
                    "color": list(col),
                    "kind": "manifold",
                    "opacity": 0.55 if multi_surface else 0.75,
                })
                po_y = mapped.as_poly(ggb_y)
                planar_cmd = None
                if po_y is not None and po_y.degree() == 1 and _is_nonvanishing_coeff(po_y.LC()):
                    try:
                        y_sol = sp.solve(mapped, ggb_y)
                        if len(y_sol) == 1:
                            y_t = _sympy_to_geogebra(y_sol[0].xreplace({ggb_x: sp.Symbol("t")}))
                            planar_cmd = f"Curve{idx} = Curve(t, {y_t}, 0, t, {_fmt_num(d_min)}, {_fmt_num(d_max)})"
                    except Exception:
                        pass
                if not planar_cmd:
                    planar_cmd = f"Curve{idx} = IntersectPath({obj_name}, xOyPlane)"
                emitted_commands.append({
                    "name": f"Curve{idx}",
                    "command": planar_cmd,
                    "color": list(col),
                    "kind": "planar_curve",
                    "only_in_3d": True,
                    "hide_helper": obj_name,
                })

            if not emitted_commands:
                # Implicit curve/quadric eq_k: F(x, y, z) = 0
                emitted_commands.append({
                    "name": obj_name,
                    "command": f"{obj_name}: {_sympy_to_geogebra(mapped)} = 0",
                    "color": list(col),
                    "kind": "manifold",
                    "opacity": 0.55 if multi_surface else 0.75,
                })

            object_names.append(obj_name)
            commands.extend(emitted_commands)

        # Add 3D Space Curve Intersection if 2 surfaces in 3D!
        if len(chosen_vars) == 3 and len(plot_exprs) == 2 and len(object_names) >= 2:
            # Check if parametric curve in terms of one axis variable exists (works even for twisted cubic!)
            e1_m = plot_exprs[0].xreplace(ast_map)
            e2_m = plot_exprs[1].xreplace(ast_map)
            param_curve_cmd = None
            t_sym = sp.Symbol("t")
            for p_var, other1, other2 in [
                (ggb_x, ggb_y, ggb_z),
                (ggb_y, ggb_x, ggb_z),
                (ggb_z, ggb_x, ggb_y),
            ]:
                try:
                    sol_pair = sp.solve([e1_m, e2_m], [other1, other2], dict=True)
                    if sol_pair and len(sol_pair) == 1 and other1 in sol_pair[0] and other2 in sol_pair[0]:
                        coord_dict = {
                            p_var: t_sym,
                            other1: sol_pair[0][other1].subs(p_var, t_sym),
                            other2: sol_pair[0][other2].subs(p_var, t_sym),
                        }
                        cx = _sympy_to_geogebra(coord_dict[ggb_x])
                        cy = _sympy_to_geogebra(coord_dict[ggb_y])
                        cz = _sympy_to_geogebra(coord_dict[ggb_z])
                        param_curve_cmd = f"SpaceCurve = Curve({cx}, {cy}, {cz}, t, {_fmt_num(d_min)}, {_fmt_num(d_max)})"
                        break
                except Exception:
                    pass

            if param_curve_cmd:
                commands.append({
                    "name": "SpaceCurve",
                    "command": param_curve_cmd,
                    "color": [245, 158, 11],
                    "kind": "intersection_curve",
                })
            else:
                commands.append({
                    "name": "SpaceCurve",
                    "command": f"SpaceCurve = IntersectPath({object_names[0]}, {object_names[1]})",
                    "color": [245, 158, 11],
                    "kind": "intersection_curve",
                })

        # Plot Real Witness Roots in GeoGebra!
        ordered_vars = lex_desc.get("ordered_variables", [])
        for r_idx, pt in enumerate(lex_desc.get("real_roots", [])[:8], start=1):
            pt_dict = {v: val for v, val in zip(ordered_vars, pt)}
            rx = pt_dict.get(axes_map["x"] or "", 0.0)
            ry = pt_dict.get(axes_map["y"] or "", 0.0) if axes_map["y"] else 0.0
            rz = pt_dict.get(axes_map["z"] or "", 0.0) if axes_map["z"] else 0.0
            pt_cmd = (
                f"Root{r_idx} = ({rx:.4f}, {ry:.4f}, {rz:.4f})"
                if axes_map["z"]
                else f"Root{r_idx} = ({rx:.4f}, {ry:.4f})"
            )
            commands.append({
                "name": f"Root{r_idx}",
                "command": pt_cmd,
                "color": [245, 158, 11],
                "kind": "witness_root",
            })

        def _short_axis_label(axis_key: str) -> str:
            v = axes_map.get(axis_key)
            return v if v else axis_key

        def _full_axis_label(axis_key: str) -> str:
            v = axes_map.get(axis_key)
            if not v:
                return axis_key.upper()
            m = symbols_map.get(v, {}).get("meaning", "")
            short_m = m.split("(")[0].strip()[:36]
            return f"{v} — {short_m}" if short_m else v

        # Choose an unobstructed 3D camera direction (top-down for 1D/2D; avoid edge-on planes in 3D)
        view_direction: list[float] | None = None
        if len(chosen_vars) <= 2:
            view_direction = [0.0, 0.0, -1.0]
        else:
            # GeoGebra's default 3D view ray (xAngle=20°, zAngle=-60°) points along ~(0.47, -0.81, 0.34).
            # If a linear plane normal is nearly orthogonal to that ray (e.g. x+y+z=1), rotate cleanly.
            v0 = (0.4698, -0.8138, 0.3420)
            for expr in plot_exprs:
                mapped_p = expr.xreplace(ast_map).as_poly(ggb_x, ggb_y, ggb_z)
                if mapped_p is not None and mapped_p.total_degree() == 1:
                    nx = float(mapped_p.coeff_monomial(ggb_x))
                    ny = float(mapped_p.coeff_monomial(ggb_y))
                    nz = float(mapped_p.coeff_monomial(ggb_z))
                    norm = math.sqrt(nx * nx + ny * ny + nz * nz)
                    if norm > 1e-9:
                        dot = abs((nx * v0[0] + ny * v0[1] + nz * v0[2]) / norm)
                        if dot < 0.25:
                            view_direction = [-2.1, -0.8, -1.1]
                            break

        return {
            "recommended_app": "3d",
            "axes_mapping": axes_map,
            "axis_labels": {
                "x": _short_axis_label("x"),
                "y": _short_axis_label("y"),
                "z": _short_axis_label("z"),
            },
            "axis_full_labels": {
                "x": _full_axis_label("x"),
                "y": _full_axis_label("y"),
                "z": _full_axis_label("z"),
            },
            "bounds": scene_bounds,
            "view_direction": view_direction,
            "used_elimination_projection": used_elimination_projection,
            "commands": commands,
            "script_text": "\n".join(c["command"] for c in commands),
        }

    # ----------------------------------------------------------------------- #
    # Internal: Plotly 1D / 2D / 3D Viewport Sampler
    # ----------------------------------------------------------------------- #
    def _sample_plotly_viewport(
        self,
        plot_exprs: list[sp.Expr],
        chosen_vars: list[str],
        axes_map: dict[str, str | None],
        symbols_map: dict[str, dict[str, Any]],
        lex_desc: dict[str, Any],
        domain: tuple[float, float],
        resolution: int,
    ) -> dict[str, Any]:
        d_min, d_max = domain
        n_dim = len(chosen_vars)
        ordered_vars = lex_desc.get("ordered_variables", [])

        # Map real roots onto chosen viewport coordinates
        mapped_roots: list[list[float]] = []
        for pt in lex_desc.get("real_roots", []):
            pt_d = {v: val for v, val in zip(ordered_vars, pt)}
            coords = [pt_d.get(cv, 0.0) for cv in chosen_vars]
            if len(coords) == 1:
                coords.append(0.0)
            mapped_roots.append(coords)

        if n_dim == 1:
            x_sym = sp.Symbol(chosen_vars[0], real=True)
            xs = np.linspace(d_min, d_max, 260)
            curves = []
            for idx, expr in enumerate(plot_exprs, start=1):
                ys = _eval_1d(expr, x_sym, xs)
                curves.append({
                    "name": f"f_{idx}({chosen_vars[0]})",
                    "latex": f"{sp.latex(expr)} = 0",
                    "y": np.round(ys, 4).tolist(),
                })
            return {
                "mode": "1D",
                "x_var": chosen_vars[0],
                "x": np.round(xs, 4).tolist(),
                "curves": curves,
                "roots": mapped_roots,
            }

        if n_dim == 2:
            vx, vy = axes_map["x"] or chosen_vars[0], axes_map["y"] or chosen_vars[1]
            sx, sy = sp.Symbol(vx, real=True), sp.Symbol(vy, real=True)
            res2 = max(45, resolution + 18)
            gx = np.linspace(d_min, d_max, res2)
            gy = np.linspace(d_min, d_max, res2)
            X, Y = np.meshgrid(gx, gy)
            contours = []
            for idx, expr in enumerate(plot_exprs, start=1):
                Z = _eval_2d(expr, sx, sy, X, Y)
                contours.append({
                    "name": f"Eq {idx}: {_pretty_math_label(expr)} = 0",
                    "latex": f"{sp.latex(expr)} = 0",
                    "z": np.round(Z, 4).tolist(),
                })
            return {
                "mode": "2D",
                "x_var": vx,
                "y_var": vy,
                "x": np.round(gx, 4).tolist(),
                "y": np.round(gy, 4).tolist(),
                "contours": contours,
                "roots": mapped_roots,
            }

        # 3D Mode: Combine explicit surface grids (z=f(x,y) or vertical cylinders/planes) AND 3D isosurface grids!
        vx = axes_map["x"] or chosen_vars[0]
        vy = axes_map["y"] or chosen_vars[1]
        vz = axes_map["z"] or chosen_vars[2]
        sx, sy, sz = sp.Symbol(vx, real=True), sp.Symbol(vy, real=True), sp.Symbol(vz, real=True)

        surfaces_3d: list[dict[str, Any]] = []
        g1d = np.linspace(d_min, d_max, resolution)
        X3, Y3, Z3 = np.meshgrid(g1d, g1d, g1d, indexing="ij")
        abs_grids: list[np.ndarray] = []

        g2d = np.linspace(d_min, d_max, max(36, resolution + 8))
        X2, Y2 = np.meshgrid(g2d, g2d)

        # Pass 1: Solve explicit z = f(x, y) surfaces and evaluate 3D volumetric grids
        pass1_items: list[dict[str, Any]] = []
        observed_z: list[float] = []
        for idx, expr in enumerate(plot_exprs, start=1):
            explicit_z_grid = None
            po_z = expr.as_poly(sz)
            if po_z is not None and po_z.degree() == 1 and _is_nonvanishing_coeff(po_z.LC()):
                try:
                    z_sols = sp.solve(expr, sz)
                    if len(z_sols) == 1:
                        Z_surf = _eval_2d(z_sols[0], sx, sy, X2, Y2)
                        explicit_z_grid = {
                            "x": np.round(g2d, 3).tolist(),
                            "y": np.round(g2d, 3).tolist(),
                            "z": np.round(Z_surf, 3).tolist(),
                        }
                        finite_z = Z_surf[np.isfinite(Z_surf) & (np.abs(Z_surf) < 5000)]
                        if finite_z.size:
                            observed_z.extend([float(np.min(finite_z)), float(np.max(finite_z))])
                except Exception:
                    pass

            V3 = _eval_3d(expr, sx, sy, sz, X3, Y3, Z3)
            abs_grids.append(np.abs(V3))
            pass1_items.append({
                "idx": idx,
                "expr": expr,
                "explicit_z_grid": explicit_z_grid,
                "V3": V3,
            })

        # Space curve intersection if >= 2 surfaces in 3D (computed before vertical surfaces so z-range is exact!)
        space_curve = None
        if len(plot_exprs) >= 2:
            # 1) Exact parametric curve along one coordinate
            t_vals = np.linspace(d_min, d_max, 220)
            coord_cap = min(500.0, max(abs(d_min), abs(d_max), 1.0) * 12.0)
            for p_sym, o1, o2 in [(sx, sy, sz), (sy, sx, sz), (sz, sx, sy)]:
                try:
                    sp_sol = sp.solve(plot_exprs[:2], [o1, o2], dict=True)
                    if sp_sol and len(sp_sol) == 1 and o1 in sp_sol[0] and o2 in sp_sol[0]:
                        c_map = {
                            p_sym: t_vals,
                            o1: _eval_1d(sp_sol[0][o1], p_sym, t_vals),
                            o2: _eval_1d(sp_sol[0][o2], p_sym, t_vals),
                        }
                        cx, cy, cz = c_map[sx], c_map[sy], c_map[sz]
                        mask = (
                            np.isfinite(cx) & np.isfinite(cy) & np.isfinite(cz)
                            & (np.abs(cx) <= coord_cap)
                            & (np.abs(cy) <= coord_cap)
                            & (np.abs(cz) <= coord_cap)
                        )
                        if np.any(mask):
                            space_curve = {
                                "x": np.round(cx[mask], 4).tolist(),
                                "y": np.round(cy[mask], 4).tolist(),
                                "z": np.round(cz[mask], 4).tolist(),
                                "ordered": True,
                            }
                            observed_z.extend([float(np.min(cz[mask])), float(np.max(cz[mask]))])
                            break
                except Exception:
                    pass

            # 2) Exact analytical circle for Sphere ∩ Plane (eliminates unordered voxel zig-zag!)
            if space_curve is None:
                space_curve = _try_sphere_plane_circle(plot_exprs[0], plot_exprs[1], sx, sy, sz)
                if space_curve is not None and space_curve["z"]:
                    observed_z.extend([min(space_curve["z"]), max(space_curve["z"])])

            # 3) General volumetric fallback (marked ordered=False so Plotly plots crisp markers, not zig-zag lines)
            if space_curve is None and len(abs_grids) >= 2:
                comb = np.sqrt(abs_grids[0] ** 2 + abs_grids[1] ** 2)
                step_diag = (d_max - d_min) / max(1, resolution - 1)
                thresh = min(float(np.percentile(comb, 1.5)), step_diag * 1.35)
                cmask = comb <= max(thresh, 0.08)
                if np.any(cmask):
                    space_curve = {
                        "x": np.round(X3[cmask].flatten()[:900], 3).tolist(),
                        "y": np.round(Y3[cmask].flatten()[:900], 3).tolist(),
                        "z": np.round(Z3[cmask].flatten()[:900], 3).tolist(),
                        "ordered": False,
                    }

        # Pass 2: Assemble 3D surfaces, converting vertical planes/cylinders (independent of sz) into smooth parametric surfaces
        z_vert_lo = min(observed_z) if observed_z else d_min
        z_vert_hi = max(observed_z) if observed_z else d_max
        if z_vert_hi - z_vert_lo < 1e-3:
            z_vert_lo, z_vert_hi = d_min, d_max
        gv = np.linspace(z_vert_lo, z_vert_hi, max(24, resolution))

        for item in pass1_items:
            idx = item["idx"]
            expr = item["expr"]
            explicit_z_grid = item["explicit_z_grid"]
            V3 = item["V3"]

            if explicit_z_grid is not None:
                surfaces_3d.append({
                    "kind": "explicit_surface",
                    "name": f"Surface {idx}",
                    "latex": f"{sp.latex(expr)} = 0",
                    "surface": explicit_z_grid,
                })
                continue

            # Try smooth parametric vertical surface when sz does not appear (e.g. y = x^2 or x - y = 0)
            vert_grid = None
            if sz not in expr.free_symbols:
                po_y = expr.as_poly(sy)
                po_x = expr.as_poly(sx)
                if po_y is not None and po_y.degree() == 1 and _is_nonvanishing_coeff(po_y.LC()):
                    try:
                        y_sol = sp.solve(expr, sy)
                        if len(y_sol) == 1:
                            yv = _eval_1d(y_sol[0], sx, g2d)
                            Xm = np.tile(g2d, (len(gv), 1))
                            Ym = np.tile(yv, (len(gv), 1))
                            Zm = np.tile(gv[:, None], (1, len(g2d)))
                            vert_grid = {
                                "x": np.round(Xm, 3).tolist(),
                                "y": np.round(Ym, 3).tolist(),
                                "z": np.round(Zm, 3).tolist(),
                            }
                    except Exception:
                        pass
                elif po_x is not None and po_x.degree() == 1 and _is_nonvanishing_coeff(po_x.LC()):
                    try:
                        x_sol = sp.solve(expr, sx)
                        if len(x_sol) == 1:
                            xv = _eval_1d(x_sol[0], sy, g2d)
                            Xm = np.tile(xv, (len(gv), 1))
                            Ym = np.tile(g2d, (len(gv), 1))
                            Zm = np.tile(gv[:, None], (1, len(g2d)))
                            vert_grid = {
                                "x": np.round(Xm, 3).tolist(),
                                "y": np.round(Ym, 3).tolist(),
                                "z": np.round(Zm, 3).tolist(),
                            }
                    except Exception:
                        pass

            if vert_grid is not None:
                surfaces_3d.append({
                    "kind": "explicit_surface",
                    "name": f"Surface {idx}",
                    "latex": f"{sp.latex(expr)} = 0",
                    "surface": vert_grid,
                })
            else:
                surfaces_3d.append({
                    "kind": "isosurface",
                    "name": f"Variety {idx}",
                    "latex": f"{sp.latex(expr)} = 0",
                    "x": np.round(X3.flatten(), 3).tolist(),
                    "y": np.round(Y3.flatten(), 3).tolist(),
                    "z": np.round(Z3.flatten(), 3).tolist(),
                    "value": np.round(V3.flatten(), 4).tolist(),
                })

        return {
            "mode": "3D",
            "x_var": vx,
            "y_var": vy,
            "z_var": vz,
            "domain": [d_min, d_max],
            "surfaces": surfaces_3d,
            "space_curve": space_curve,
            "roots": mapped_roots,
        }


# --------------------------------------------------------------------------- #
# Numerical Grid Helpers & Term Describer
# --------------------------------------------------------------------------- #
def _pretty_math_label(expr: sp.Expr) -> str:
    """Clean Unicode math label for Plotly legends (no raw Python ** or *)."""
    sup_map = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
    s = str(expr)
    s = re.sub(r"\*\*(-?\d+)", lambda m: m.group(1).translate(sup_map), s)
    s = s.replace("**", "^").replace("*", "·").replace(" - ", " − ")
    return s


def _describe_terms(expr: sp.Expr, symbols_map: dict[str, dict[str, Any]]) -> list[str]:
    terms = sp.Add.make_args(sp.expand(expr))
    out: list[str] = []
    for t in terms[:8]:
        syms_in_t = [nm for nm in symbols_map if sp.Symbol(nm, real=True) in t.free_symbols]
        t_ltx = sp.latex(t)
        if not syms_in_t:
            out.append(f"Constant offset term \\({t_ltx}\\)")
        else:
            desc = " × ".join(f"\\({symbol_to_latex(s)}\\) ({symbols_map[s]['meaning']})" for s in syms_in_t)
            out.append(f"Term \\({t_ltx}\\): contribution from {desc}")
    return out


def _sphere_coeffs(
    expr: sp.Expr, sx: sp.Symbol, sy: sp.Symbol, sz: sp.Symbol
) -> tuple[np.ndarray, float] | None:
    """
    If expr = a(x^2 + y^2 + z^2) + b·(x, y, z) + c with a != 0 and no cross terms,
    return (center, radius); otherwise None. A degenerate (imaginary or zero) sphere returns None.
    """
    poly = expr.as_poly(sx, sy, sz)
    if poly is None or poly.total_degree() != 2:
        return None
    try:
        a = float(poly.coeff_monomial(sx**2))
        if abs(a) < 1e-12:
            return None
        if abs(float(poly.coeff_monomial(sy**2)) - a) > 1e-9 or abs(float(poly.coeff_monomial(sz**2)) - a) > 1e-9:
            return None
        for cross in (sx * sy, sx * sz, sy * sz):
            if abs(float(poly.coeff_monomial(cross))) > 1e-12:
                return None
        b = np.array([float(poly.coeff_monomial(v)) for v in (sx, sy, sz)]) / a
        c = float(poly.coeff_monomial(1)) / a
    except (TypeError, ValueError):
        return None
    center = -b / 2.0
    r_sq = float(center @ center) - c
    if r_sq <= 1e-12:
        return None
    return center, math.sqrt(r_sq)


def _plane_coeffs(
    expr: sp.Expr, sx: sp.Symbol, sy: sp.Symbol, sz: sp.Symbol
) -> tuple[np.ndarray, float] | None:
    """If expr = n·(x, y, z) + d is a genuine plane, return (n, d); otherwise None."""
    poly = expr.as_poly(sx, sy, sz)
    if poly is None or poly.total_degree() != 1:
        return None
    try:
        normal = np.array([float(poly.coeff_monomial(v)) for v in (sx, sy, sz)])
        offset = float(poly.coeff_monomial(1))
    except (TypeError, ValueError):
        return None
    if float(np.linalg.norm(normal)) < 1e-12:
        return None
    return normal, offset


def _try_sphere_plane_circle(
    e1: sp.Expr,
    e2: sp.Expr,
    sx: sp.Symbol,
    sy: sp.Symbol,
    sz: sp.Symbol,
    n_points: int = 241,
) -> dict[str, Any] | None:
    """
    Exact ordered parametrization of the circle S ∩ P for a sphere S and a plane P (either order).

    With sphere centre c, radius R, unit plane normal n̂ and signed distance δ = (n̂·c + d/|n|),
    the circle has centre c - δ n̂ and radius ρ = sqrt(R² - δ²); it is traced as
    centre + ρ (cos t · u + sin t · w) for an orthonormal basis {u, w} of the plane.
    Returns None when the inputs are not a sphere/plane pair or the plane misses the sphere.
    """
    for sphere_expr, plane_expr in ((e1, e2), (e2, e1)):
        sphere = _sphere_coeffs(sphere_expr, sx, sy, sz)
        plane = _plane_coeffs(plane_expr, sx, sy, sz)
        if sphere is None or plane is None:
            continue
        center, radius = sphere
        normal, offset = plane
        n_len = float(np.linalg.norm(normal))
        n_hat = normal / n_len
        delta = float(n_hat @ center) + offset / n_len
        rho_sq = radius * radius - delta * delta
        if rho_sq < 0.0:
            return None  # plane does not meet the sphere: real intersection is empty
        rho = math.sqrt(max(rho_sq, 0.0))
        circ_center = center - delta * n_hat

        helper = np.array([1.0, 0.0, 0.0]) if abs(n_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        u = np.cross(n_hat, helper)
        u /= np.linalg.norm(u)
        w = np.cross(n_hat, u)

        t = np.linspace(0.0, 2.0 * math.pi, n_points)
        pts = circ_center[None, :] + rho * (np.cos(t)[:, None] * u[None, :] + np.sin(t)[:, None] * w[None, :])
        return {
            "x": np.round(pts[:, 0], 4).tolist(),
            "y": np.round(pts[:, 1], 4).tolist(),
            "z": np.round(pts[:, 2], 4).tolist(),
            "ordered": True,
        }
    return None


def _eval_1d(expr: sp.Expr, x_sym: sp.Symbol, xs: np.ndarray) -> np.ndarray:
    fn = sp.lambdify(x_sym, expr, modules=["numpy"])
    with np.errstate(all="ignore"):
        try:
            ys = fn(xs)
            if np.isscalar(ys):
                ys = np.full_like(xs, float(ys))
            ys = np.asarray(ys, dtype=float)
        except Exception:
            ys = np.array([float(expr.subs(x_sym, float(v))) for v in xs], dtype=float)
    return np.nan_to_num(ys, nan=1e4, posinf=1e4, neginf=-1e4)


def _eval_2d(expr: sp.Expr, sx: sp.Symbol, sy: sp.Symbol, X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    fn = sp.lambdify((sx, sy), expr, modules=["numpy"])
    with np.errstate(all="ignore"):
        try:
            Z = fn(X, Y)
            if np.isscalar(Z):
                Z = np.full_like(X, float(Z))
            Z = np.asarray(Z, dtype=float)
        except Exception:
            Z = np.zeros_like(X, dtype=float)
            for i in range(X.shape[0]):
                for j in range(X.shape[1]):
                    try:
                        Z[i, j] = float(expr.subs({sx: float(X[i, j]), sy: float(Y[i, j])}))
                    except Exception:
                        Z[i, j] = np.nan
    return np.nan_to_num(Z, nan=1e4, posinf=1e4, neginf=-1e4)


def _eval_3d(
    expr: sp.Expr,
    sx: sp.Symbol,
    sy: sp.Symbol,
    sz: sp.Symbol,
    X: np.ndarray,
    Y: np.ndarray,
    Z: np.ndarray,
) -> np.ndarray:
    fn = sp.lambdify((sx, sy, sz), expr, modules=["numpy"])
    with np.errstate(all="ignore"):
        try:
            V = fn(X, Y, Z)
            if np.isscalar(V):
                V = np.full_like(X, float(V))
            V = np.asarray(V, dtype=float)
        except Exception:
            V = np.zeros_like(X, dtype=float)
    return np.nan_to_num(V, nan=1e4, posinf=1e4, neginf=-1e4)
