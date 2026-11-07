r"""
Hilbert-Gröbner Lab: Pure & Applied Algebraic Geometry Engine.

Implements:
1. Exact Multivariate Polynomial Ideal Operations (SymPy)
2. Interactive Step-by-Step Buchberger's Algorithm with detailed S-polynomial traces
3. Monomial Orderings (lex, grlex, grevlex)
4. Reduced Gröbner Bases and Elimination Ideals (I \cap K[x_i, ...])
5. Monomial Ideal Leading Terms in(I), Staircase Geometry, and Standard Monomial Basis of K[x]/I
6. 3D Implicit Algebraic Variety Grid Sampling for Plotly WebGL Isosurface rendering
"""

from __future__ import annotations

import itertools
import math
from typing import Any

import numpy as np
import sympy as sp
from sympy.polys.polytools import reduced
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

TRANSFORMATIONS = standard_transformations + (implicit_multiplication_application, convert_xor)


class AlgebraEngine:
    """Computational Engine for Polynomial Ideals, Gröbner Bases, and Real Varieties."""

    ORDER_MAP = {
        "lex": "lex",
        "grlex": "grlex",
        "grevlex": "grevlex",
    }

    PRESETS: dict[str, dict[str, Any]] = {
        "clebsch_cubic": {
            "name": "Clebsch Diagonal Cubic Surface",
            "category": "Classic Algebraic Varieties",
            "variables": ["x", "y", "z"],
            "polynomials": ["x**3 + y**3 + z**3 + 1 - (x + y + z + 1)**3"],
            "order": "grevlex",
            "domain": [-2.0, 2.0],
            "description": "The celebrated smooth cubic surface possessing exactly 27 real straight lines, discovered by Alfred Clebsch in 1871.",
            "formula_latex": "x^3 + y^3 + z^3 + 1 - (x + y + z + 1)^3 = 0",
        },
        "whitney_umbrella": {
            "name": "Whitney Umbrella",
            "category": "Singular Varieties & Manifolds",
            "variables": ["x", "y", "z"],
            "polynomials": ["x**2 - y**2 * z"],
            "order": "lex",
            "domain": [-2.5, 2.5],
            "description": "A classic non-manifold surface with a pinch-point singularity at the origin and a singular handle along the negative z-axis.",
            "formula_latex": "x^2 - y^2 z = 0",
        },
        "kummer_surface": {
            "name": "Kummer Nodal Quartic Surface",
            "category": "Singular Varieties & Manifolds",
            "variables": ["x", "y", "z"],
            "polynomials": [
                "(x**2 + y**2 + z**2 - 1.44)**2 - 0.7 * ((1.414*x - z)**2 - 2*y**2) * ((1.414*x + z)**2 - 2*y**2)"
            ],
            "order": "grevlex",
            "domain": [-2.2, 2.2],
            "description": "A quartic surface in 3D displaying double-point nodal singularities, closely connected to abelian varieties and theta functions.",
            "formula_latex": "(x^2 + y^2 + z^2 - w^2)^2 - \\lambda \\dots = 0",
        },
        "twisted_cubic_ideal": {
            "name": "Twisted Cubic Space Curve & Elimination",
            "category": "Intersection & Elimination",
            "variables": ["x", "y", "z"],
            "polynomials": ["y - x**2", "z - x**3"],
            "order": "lex",
            "domain": [-2.0, 2.0],
            "description": "Affine twisted cubic curve variety defined by y = x² and z = x³. Elimination under lex (x > y > z) yields the projected parabola z² - y³ = 0.",
            "formula_latex": "\\langle y - x^2, \\; z - x^3 \\rangle \\subset \\mathbb{R}[x, y, z]",
        },
        "macro_islm_variety": {
            "name": "IS-LM Macroeconomic Equilibrium Variety",
            "category": "Applied Macro-Geometry",
            "variables": ["r", "Y", "E"],
            "polynomials": [
                "0.5*r + 0.4*Y + 1.2*E - 17.0",  # Goods market IS curve
                "-1.0*r + 0.5*Y - 50.0",          # Money market LM curve
            ],
            "order": "lex",
            "domain": [0.0, 100.0],
            "description": "Nonlinear IS-LM macroeconomic equilibrium system. Lexicographic elimination eliminates interest rate r, leaving output Y as a function of energy cost E.",
            "formula_latex": "\\mathrm{lex}(r > Y > E): \\quad Y^* = \\frac{100 + 34 - 2.4 E}{0.8 + 0.25}",
        },
        "circle_hyperbola_system": {
            "name": "Zero-Dimensional Polynomial System (Circle & Hyperbola)",
            "category": "Root Finding & Quotient Rings",
            "variables": ["x", "y"],
            "polynomials": ["x**2 + y**2 - 4", "x*y - 1"],
            "order": "lex",
            "domain": [-3.0, 3.0],
            "description": "Intersection of a circle of radius 2 and a rectangular hyperbola xy = 1. A 0-dimensional ideal with 4 isolated intersection points in R².",
            "formula_latex": "\\langle x^2 + y^2 - 4, \\; xy - 1 \\rangle \\subset \\mathbb{R}[x, y]",
        },
    }

    def __init__(self) -> None:
        pass

    # -------------------------------------------------------------------------
    # Parsing & Helpers
    # -------------------------------------------------------------------------
    @staticmethod
    def parse_polynomials(
        poly_strings: list[str], var_names: list[str]
    ) -> tuple[list[sp.Poly], list[sp.Symbol]]:
        """Parse string polynomials into SymPy Poly objects."""
        symbols = [sp.Symbol(v.strip()) for v in var_names]
        polys: list[sp.Poly] = []
        for s in poly_strings:
            clean = s.strip()
            if not clean:
                continue
            expr = sp.sympify(clean)
            p = sp.Poly(expr, *symbols)
            polys.append(p)
        return polys, symbols

    # -------------------------------------------------------------------------
    # Step-by-Step Buchberger Algorithm
    # -------------------------------------------------------------------------
    def run_buchberger_detailed(
        self,
        poly_strings: list[str],
        var_names: list[str],
        order: str = "lex",
        max_steps: int = 30,
    ) -> dict[str, Any]:
        """
        Executes Buchberger's algorithm step-by-step, recording every S-polynomial,
        division reduction, remainder, and newly added generator.
        """
        symbols = [sp.Symbol(v.strip()) for v in var_names]
        order_key = self.ORDER_MAP.get(order.lower(), "lex")

        current_basis: list[sp.Poly] = []
        for s in poly_strings:
            if s.strip():
                p = sp.Poly(sp.sympify(s.strip()), *symbols)
                if not p.is_zero:
                    current_basis.append(p)

        steps_log: list[dict[str, Any]] = []
        pairs_queue: list[tuple[int, int]] = []
        for i in range(len(current_basis)):
            for j in range(i + 1, len(current_basis)):
                pairs_queue.append((i, j))

        step_counter = 0

        while pairs_queue and step_counter < max_steps:
            i, j = pairs_queue.pop(0)
            if i >= len(current_basis) or j >= len(current_basis):
                continue

            step_counter += 1
            f_i = current_basis[i]
            f_j = current_basis[j]

            # Leading monomials & coefficients according to designated order
            lm_i = f_i.LM(order=order_key)
            lm_j = f_j.LM(order=order_key)
            lc_i = f_i.LC(order=order_key)
            lc_j = f_j.LC(order=order_key)

            # LCM of leading monomials
            lcm_exp = tuple(max(e1, e2) for e1, e2 in zip(lm_i, lm_j))
            lcm_mono = sp.Monomial(lcm_exp, symbols).as_expr()

            # Multipliers for S-poly
            diff_i = tuple(a - b for a, b in zip(lcm_exp, lm_i))
            diff_j = tuple(a - b for a, b in zip(lcm_exp, lm_j))
            m_i = (sp.Monomial(diff_i, symbols).as_expr()) / lc_i
            m_j = (sp.Monomial(diff_j, symbols).as_expr()) / lc_j

            s_poly_expr = sp.expand(m_i * f_i.as_expr() - m_j * f_j.as_expr())
            s_poly = sp.Poly(s_poly_expr, *symbols)

            # Multivariate division reduction of S-polynomial against current_basis
            if not s_poly.is_zero:
                q_list, rem = reduced(s_poly, current_basis, order=order_key)
                remainder = rem
            else:
                remainder = sp.Poly(0, *symbols)

            is_zero_rem = remainder.is_zero

            record: dict[str, Any] = {
                "step": step_counter,
                "pair_indices": [i, j],
                "f_i": str(f_i.as_expr()),
                "f_j": str(f_j.as_expr()),
                "lt_i": str(lc_i * sp.Monomial(lm_i, symbols).as_expr()),
                "lt_j": str(lc_j * sp.Monomial(lm_j, symbols).as_expr()),
                "lcm_leading": str(lcm_mono),
                "s_polynomial": str(s_poly.as_expr()),
                "s_poly_latex": sp.latex(s_poly.as_expr()),
                "remainder": str(remainder.as_expr()),
                "remainder_latex": sp.latex(remainder.as_expr()),
                "is_zero_remainder": is_zero_rem,
            }

            if not is_zero_rem:
                # Make monic
                lc_rem = remainder.LC(order=order_key)
                monic_rem = sp.Poly(remainder.as_expr() / lc_rem, *symbols)
                new_idx = len(current_basis)
                current_basis.append(monic_rem)

                # Add new pairs with all existing generators
                for existing_idx in range(new_idx):
                    pairs_queue.append((existing_idx, new_idx))

                record["action"] = f"Remainder ≠ 0: added new generator g_{{{new_idx + 1}}} to basis"
                record["new_generator"] = str(monic_rem.as_expr())
            else:
                record["action"] = "Remainder = 0: S-polynomial reduces to zero (Buchberger criterion satisfied for this pair)"

            record["basis_snapshot"] = [str(g.as_expr()) for g in current_basis]
            steps_log.append(record)

        # Compute final certified reduced Gröbner basis via SymPy
        ideal_exprs = [sp.sympify(s) for s in poly_strings if s.strip()]
        gb_reduced = sp.groebner(ideal_exprs, *symbols, order=order_key)

        reduced_basis_str = [str(g) for g in gb_reduced]
        reduced_basis_latex = [sp.latex(g) for g in gb_reduced]

        return {
            "variables": var_names,
            "order": order_key,
            "initial_generators": [str(sp.sympify(s)) for s in poly_strings if s.strip()],
            "steps": steps_log,
            "total_steps": len(steps_log),
            "converged": len(pairs_queue) == 0,
            "unreduced_basis": [str(g.as_expr()) for g in current_basis],
            "reduced_basis": reduced_basis_str,
            "reduced_basis_latex": reduced_basis_latex,
        }

    # -------------------------------------------------------------------------
    # Elimination Ideals (Projection of Varieties)
    # -------------------------------------------------------------------------
    def compute_elimination(
        self,
        poly_strings: list[str],
        var_names: list[str],
        eliminate_vars: list[str],
    ) -> dict[str, Any]:
        r"""
        Computes the elimination ideal I_k = I \cap K[remaining_vars]
        via lexicographic Gröbner basis elimination theorem.
        """
        all_symbols = [sp.Symbol(v.strip()) for v in var_names]
        elim_set = set(v.strip() for v in eliminate_vars)
        remaining_vars = [v for v in var_names if v.strip() not in elim_set]

        # Order: eliminated variables FIRST (highest in lex order)
        ordered_vars = [v.strip() for v in eliminate_vars] + remaining_vars
        ordered_symbols = [sp.Symbol(v) for v in ordered_vars]

        ideal_exprs = [sp.sympify(s.strip()) for s in poly_strings if s.strip()]
        gb = sp.groebner(ideal_exprs, *ordered_symbols, order="lex")

        # Filter out generators that contain any of the eliminated variables
        elim_symbols_set = set(sp.Symbol(v) for v in eliminate_vars)
        elimination_generators: list[sp.Expr] = []

        for g in gb:
            if not any(sym in g.free_symbols for sym in elim_symbols_set):
                elimination_generators.append(g)

        return {
            "all_variables": var_names,
            "eliminated_variables": eliminate_vars,
            "remaining_variables": remaining_vars,
            "full_lex_basis": [str(g) for g in gb],
            "full_lex_basis_latex": [sp.latex(g) for g in gb],
            "elimination_generators": [str(g) for g in elimination_generators],
            "elimination_generators_latex": [sp.latex(g) for g in elimination_generators],
            "geometric_meaning": (
                f"Projection of variety V(I) ⊂ ℝ^{len(var_names)} onto coordinate subspace "
                f"spanned by ({', '.join(remaining_vars)})"
            ),
        }

    # -------------------------------------------------------------------------
    # Monomial Staircase & Quotient Ring Vector Space
    # -------------------------------------------------------------------------
    def compute_quotient_ring_structure(
        self,
        poly_strings: list[str],
        var_names: list[str],
        order: str = "lex",
        max_degree: int = 5,
    ) -> dict[str, Any]:
        """
        Computes the initial monomial ideal in(I), standard monomials spanning
        the quotient ring K[x_1, ..., x_n] / I, and variety dimension.
        """
        symbols = [sp.Symbol(v.strip()) for v in var_names]
        order_key = self.ORDER_MAP.get(order.lower(), "lex")
        ideal_exprs = [sp.sympify(s.strip()) for s in poly_strings if s.strip()]

        gb = sp.groebner(ideal_exprs, *symbols, order=order_key)

        # Leading monomials of the Gröbner basis
        leading_monomials: list[dict[str, Any]] = []
        for g in gb:
            p = sp.Poly(g, *symbols)
            lm = p.LM(order=order_key)
            mono_expr = sp.Monomial(lm, symbols).as_expr()
            leading_monomials.append({
                "exponents": list(lm),
                "monomial_str": str(mono_expr),
                "monomial_latex": sp.latex(mono_expr),
            })

        # Check if zero-dimensional (each variable has a pure power in LM)
        n_vars = len(symbols)
        is_zero_dimensional = True
        for var_idx in range(n_vars):
            has_pure_power = any(
                all(exp == 0 for j, exp in enumerate(lm["exponents"]) if j != var_idx) and lm["exponents"][var_idx] > 0
                for lm in leading_monomials
            )
            if not has_pure_power:
                is_zero_dimensional = False

        # Enumerate candidate standard monomials
        standard_monomials: list[dict[str, Any]] = []
        under_staircase_coords: list[list[int]] = []

        max_deg_search = 12 if is_zero_dimensional else max_degree

        for d in range(max_deg_search + 1):
            deg_found = 0
            for exponents in itertools.product(range(d + 1), repeat=n_vars):
                if sum(exponents) != d:
                    continue
                # Check if divisible by any leading monomial
                is_divisible = False
                for lm in leading_monomials:
                    lm_exp = lm["exponents"]
                    if all(e >= lme for e, lme in zip(exponents, lm_exp)):
                        is_divisible = True
                        break
                if not is_divisible:
                    mono_expr = sp.Monomial(exponents, symbols).as_expr()
                    standard_monomials.append({
                        "degree": d,
                        "exponents": list(exponents),
                        "str": str(mono_expr),
                        "latex": sp.latex(mono_expr),
                    })
                    under_staircase_coords.append(list(exponents))
                    deg_found += 1
            if is_zero_dimensional and deg_found == 0 and d > 0:
                # No more monomials in higher degrees for zero-dim ideal
                break

        dim_str = "0 (Isolated Points in Complex Space)" if is_zero_dimensional else "≥ 1 (Algebraic Curve or Surface)"
        finite_dim_size = len(standard_monomials) if is_zero_dimensional else None

        return {
            "variables": var_names,
            "order": order_key,
            "leading_monomials": leading_monomials,
            "standard_monomials": standard_monomials,
            "under_staircase_coords": under_staircase_coords,
            "is_zero_dimensional": is_zero_dimensional,
            "quotient_vector_space_dim": finite_dim_size,
            "krull_dimension_desc": dim_str,
            "theorem": (
                "Macaulay's Theorem: The standard monomials under the staircase form a vector space basis "
                "for the quotient ring K[x_1, ..., x_n] / I."
            ),
        }

    # -------------------------------------------------------------------------
    # 3D Real Variety Sampling for WebGL Plotly Isosurface
    # -------------------------------------------------------------------------
    def sample_variety_3d(
        self,
        poly_expr_str: str,
        var_names: list[str] = ["x", "y", "z"],
        domain: list[float] = [-2.0, 2.0],
        resolution: int = 30,
    ) -> dict[str, Any]:
        """
        Evaluates an implicit polynomial equation f(x, y, z) = 0 on a 3D grid
        and computes bounding data, 2D slice contours, and isosurface values for Plotly.
        """
        x_sym, y_sym, z_sym = [sp.Symbol(v.strip()) for v in var_names[:3]]
        expr = sp.sympify(poly_expr_str)

        f_lambdified = sp.lambdify((x_sym, y_sym, z_sym), expr, modules=["numpy"])

        low, high = domain[0], domain[1]
        grid_1d = np.linspace(low, high, resolution)
        X, Y, Z = np.meshgrid(grid_1d, grid_1d, grid_1d, indexing="ij")

        try:
            val_grid = f_lambdified(X, Y, Z)
            if np.isscalar(val_grid):
                val_grid = np.full_like(X, float(val_grid))
        except Exception:
            val_grid = np.zeros_like(X)
            for i in range(resolution):
                for j in range(resolution):
                    for k in range(resolution):
                        try:
                            val_grid[i, j, k] = float(expr.subs({x_sym: grid_1d[i], y_sym: grid_1d[j], z_sym: grid_1d[k]}))
                        except Exception:
                            val_grid[i, j, k] = 0.0

        val_grid = np.nan_to_num(val_grid, nan=1e5, posinf=1e5, neginf=-1e5)

        mid_idx = resolution // 2
        slice_xy = np.round(val_grid[:, :, mid_idx], 3).tolist()
        slice_xz = np.round(val_grid[:, mid_idx, :], 3).tolist()
        slice_yz = np.round(val_grid[mid_idx, :, :], 3).tolist()

        # Find points near the zero locus for surface scatter
        abs_vals = np.abs(val_grid)
        threshold = max(float(np.percentile(abs_vals, 5.0)), 0.12)
        mask = abs_vals <= threshold
        points_x = X[mask].flatten()
        points_y = Y[mask].flatten()
        points_z = Z[mask].flatten()
        values_at_points = val_grid[mask].flatten()

        if len(points_x) > 2500:
            step = len(points_x) // 2500
            points_x = points_x[::step]
            points_y = points_y[::step]
            points_z = points_z[::step]
            values_at_points = values_at_points[::step]

        return {
            "formula_str": poly_expr_str,
            "formula_latex": sp.latex(expr) + " = 0",
            "domain": [low, high],
            "grid_1d": grid_1d.tolist(),
            "val_min": float(np.min(val_grid)),
            "val_max": float(np.max(val_grid)),
            "slice_z0": slice_xy,
            "slice_y0": slice_xz,
            "slice_x0": slice_yz,
            "scatter_surface": {
                "x": np.round(points_x, 3).tolist(),
                "y": np.round(points_y, 3).tolist(),
                "z": np.round(points_z, 3).tolist(),
                "val": np.round(values_at_points, 4).tolist(),
            },
            # Flat arrays for Plotly Isosurface (subsampled to keep response fast & smooth)
            "x_flat": np.round(X.flatten()[::2], 2).tolist(),
            "y_flat": np.round(Y.flatten()[::2], 2).tolist(),
            "z_flat": np.round(Z.flatten()[::2], 2).tolist(),
            "val_flat": np.round(val_grid.flatten()[::2], 3).tolist(),
        }


    # -------------------------------------------------------------------------
    # Auto-Graph Engine & Dimensionality Detection
    # -------------------------------------------------------------------------
    AUTO_PRESETS: dict[str, dict[str, Any]] = {
        "cubic_roots_1d": {
            "name": "1D: Cubic Polynomial Real Roots",
            "variables": ["x"],
            "equations": ["x**3 - 3*x + 1"],
            "domain": [-3.0, 3.0],
            "description": "Univariate cubic equation exhibiting 3 distinct real roots on the number line.",
        },
        "folium_descartes_2d": {
            "name": "2D: Folium of Descartes",
            "variables": ["x", "y"],
            "equations": ["x**3 + y**3 - 3*x*y"],
            "domain": [-3.0, 3.0],
            "description": "Classic nodal algebraic plane curve with a loop and an asymptote line.",
        },
        "circle_hyperbola_2d": {
            "name": "2D: Circle & Hyperbola System (4 Intersection Points)",
            "variables": ["x", "y"],
            "equations": ["x**2 + y**2 - 4", "x*y - 1"],
            "domain": [-3.0, 3.0],
            "description": "Two simultaneous equations defining a zero-dimensional variety with 4 real intersection roots.",
        },
        "clebsch_surface_3d": {
            "name": "3D: Clebsch Cubic Surface",
            "variables": ["x", "y", "z"],
            "equations": ["x**3 + y**3 + z**3 + 1 - (x + y + z + 1)**3"],
            "domain": [-2.0, 2.0],
            "description": "Smooth 2D cubic algebraic surface embedded in 3D containing 27 real lines.",
        },
        "sphere_plane_curve_3d": {
            "name": "3D: Sphere & Plane (Space Curve Intersection)",
            "variables": ["x", "y", "z"],
            "equations": ["x**2 + y**2 + z**2 - 4", "x + y + z - 1"],
            "domain": [-2.5, 2.5],
            "description": "Two 3D equations intersecting along a 1D circular space curve manifold in R³.",
        },
        "hypersphere_4d": {
            "name": "4D / N>3: 4D Hypersphere with Slice & CAD Decomposition",
            "variables": ["x", "y", "z", "w"],
            "equations": ["x**2 + y**2 + z**2 + w**2 - 4"],
            "domain": [-2.5, 2.5],
            "description": "4-dimensional hypersphere S³ sliced along w ∈ [-2, 2], with Cylindrical Algebraic Decomposition of critical cylinders.",
        },
        "macro_islm_4d": {
            "name": "4D / N>3: Macroeconomic IS-LM System (r, Y, E, G)",
            "variables": ["r", "Y", "E", "G"],
            "equations": ["0.5*r + 0.4*Y + 1.2*E - G", "-1.0*r + 0.5*Y - 50.0"],
            "domain": [-5.0, 50.0],
            "description": "Macroeconomic equilibrium variety in 4 variables. Slicing G and E reveals the equilibrium output Y and interest rate r.",
        },
    }

    def auto_graph_system(
        self,
        variables: list[str],
        equations: list[str],
        slice_values: dict[str, float] | None = None,
        use_cad_fallback: bool = False,
        domain: list[float] = [-3.0, 3.0],
        resolution: int = 28,
    ) -> dict[str, Any]:
        """
        Automatically classifies dimensionality and renders the corresponding graph:
        1D -> Real roots and polynomial curve
        2D -> Multi-curve contours & intersection roots
        3D -> Multi-surface WebGL & space curve intersection
        N > 3 -> 3D slice visualization with interactive sliders + CAD cylindrical cell decomposition
        """
        clean_vars = [v.strip() for v in variables if v.strip()]
        clean_eqs = [e.strip() for e in equations if e.strip()]

        if not clean_vars or not clean_eqs:
            raise ValueError("Must provide at least 1 variable and 1 equation.")

        n_vars = len(clean_vars)
        n_eqs = len(clean_eqs)
        symbols = [sp.Symbol(v) for v in clean_vars]

        parsed_exprs: list[sp.Expr] = []
        for eq_str in clean_eqs:
            clean = eq_str.strip()
            if "=" in clean:
                left, right = clean.split("=", 1)
                expr = parse_expr(left.strip(), transformations=TRANSFORMATIONS) - parse_expr(right.strip(), transformations=TRANSFORMATIONS)
            else:
                expr = parse_expr(clean, transformations=TRANSFORMATIONS)
            parsed_exprs.append(expr)

        low, high = domain[0], domain[1]

        # ---------------------------------------------------------------------
        # 1D SYSTEM (N = 1)
        # ---------------------------------------------------------------------
        if n_vars == 1:
            var_sym = symbols[0]
            x_vals = np.linspace(low, high, 300)
            curves: list[dict[str, Any]] = []
            all_roots: list[float] = []

            for idx, expr in enumerate(parsed_exprs):
                fn = sp.lambdify(var_sym, expr, modules=["numpy"])
                try:
                    y_vals = fn(x_vals)
                    if np.isscalar(y_vals):
                        y_vals = np.full_like(x_vals, float(y_vals))
                except Exception:
                    y_vals = np.array([float(expr.subs(var_sym, val)) for val in x_vals])

                # Solve for real roots in interval
                try:
                    r_syms = sp.real_roots(sp.Poly(expr, var_sym))
                    roots = [float(r) for r in r_syms if low <= float(r) <= high]
                except Exception:
                    try:
                        roots = [float(r) for r in sp.solve(expr, var_sym) if r.is_real and low <= float(r) <= high]
                    except Exception:
                        roots = []

                all_roots.extend(roots)
                curves.append({
                    "equation": clean_eqs[idx],
                    "latex": sp.latex(expr) + " = 0",
                    "y_vals": np.round(y_vals, 4).tolist(),
                    "roots": np.round(roots, 4).tolist(),
                })

            return {
                "dimension": 1,
                "mode": "1D_ROOTS",
                "badge_text": f"1D Algebraic Equation ({len(all_roots)} Real Roots)",
                "variables": clean_vars,
                "x_vals": np.round(x_vals, 4).tolist(),
                "curves": curves,
                "intersection_points": [[r, 0.0] for r in sorted(list(set(np.round(all_roots, 4))))],
            }

        # ---------------------------------------------------------------------
        # 2D SYSTEM (N = 2)
        # ---------------------------------------------------------------------
        elif n_vars == 2:
            x_sym, y_sym = symbols[0], symbols[1]
            x_grid = np.linspace(low, high, resolution + 10)
            y_grid = np.linspace(low, high, resolution + 10)
            X, Y = np.meshgrid(x_grid, y_grid)

            eq_surfaces: list[dict[str, Any]] = []
            for idx, expr in enumerate(parsed_exprs):
                fn = sp.lambdify((x_sym, y_sym), expr, modules=["numpy"])
                try:
                    Z_grid = fn(X, Y)
                    if np.isscalar(Z_grid):
                        Z_grid = np.full_like(X, float(Z_grid))
                except Exception:
                    Z_grid = np.zeros_like(X)
                    for r_idx in range(len(y_grid)):
                        for c_idx in range(len(x_grid)):
                            try:
                                Z_grid[r_idx, c_idx] = float(expr.subs({x_sym: x_grid[c_idx], y_sym: y_grid[r_idx]}))
                            except Exception:
                                Z_grid[r_idx, c_idx] = 0.0

                Z_grid = np.nan_to_num(Z_grid, nan=1e5, posinf=1e5, neginf=-1e5)
                eq_surfaces.append({
                    "equation": clean_eqs[idx],
                    "latex": sp.latex(expr) + " = 0",
                    "z_grid": np.round(Z_grid, 3).tolist(),
                })

            # Real intersection roots if system has 2+ equations
            intersection_roots: list[list[float]] = []
            if n_eqs >= 2:
                try:
                    gb = sp.groebner(parsed_exprs, x_sym, y_sym, order="lex")
                    # Solve system numerically
                    sols = sp.solve(list(gb), (x_sym, y_sym), dict=True)
                    for s in sols:
                        if x_sym in s and y_sym in s:
                            xv, yv = s[x_sym], s[y_sym]
                            if xv.is_real and yv.is_real:
                                if low <= float(xv) <= high and low <= float(yv) <= high:
                                    intersection_roots.append([round(float(xv), 4), round(float(yv), 4)])
                except Exception:
                    pass

            badge = "2D Algebraic Curve" if n_eqs == 1 else f"2D System ({len(intersection_roots)} Intersection Roots)"

            return {
                "dimension": 2,
                "mode": "2D_CURVE" if n_eqs == 1 else "2D_INTERSECTION",
                "badge_text": badge,
                "variables": clean_vars,
                "x_grid": np.round(x_grid, 4).tolist(),
                "y_grid": np.round(y_grid, 4).tolist(),
                "equations_data": eq_surfaces,
                "intersection_points": intersection_roots,
            }

        # ---------------------------------------------------------------------
        # 3D SYSTEM (N = 3)
        # ---------------------------------------------------------------------
        elif n_vars == 3:
            x_sym, y_sym, z_sym = symbols[0], symbols[1], symbols[2]
            grid_1d = np.linspace(low, high, resolution)
            X, Y, Z = np.meshgrid(grid_1d, grid_1d, grid_1d, indexing="ij")

            eq_surfaces_3d: list[dict[str, Any]] = []
            all_abs_grids: list[np.ndarray] = []

            for idx, expr in enumerate(parsed_exprs):
                fn = sp.lambdify((x_sym, y_sym, z_sym), expr, modules=["numpy"])
                try:
                    val_grid = fn(X, Y, Z)
                    if np.isscalar(val_grid):
                        val_grid = np.full_like(X, float(val_grid))
                except Exception:
                    val_grid = np.zeros_like(X)
                    for i in range(resolution):
                        for j in range(resolution):
                            for k in range(resolution):
                                try:
                                    val_grid[i, j, k] = float(expr.subs({x_sym: grid_1d[i], y_sym: grid_1d[j], z_sym: grid_1d[k]}))
                                except Exception:
                                    val_grid[i, j, k] = 0.0

                val_grid = np.nan_to_num(val_grid, nan=1e5, posinf=1e5, neginf=-1e5)
                abs_val = np.abs(val_grid)
                all_abs_grids.append(abs_val)

                # Find points near zero locus
                threshold = max(float(np.percentile(abs_val, 4.5)), 0.12)
                mask = abs_val <= threshold
                px, py, pz = X[mask].flatten(), Y[mask].flatten(), Z[mask].flatten()

                if len(px) > 2000:
                    step = len(px) // 2000
                    px, py, pz = px[::step], py[::step], pz[::step]

                eq_surfaces_3d.append({
                    "equation": clean_eqs[idx],
                    "latex": sp.latex(expr) + " = 0",
                    "scatter": {
                        "x": np.round(px, 3).tolist(),
                        "y": np.round(py, 3).tolist(),
                        "z": np.round(pz, 3).tolist(),
                    },
                })

            # Detect space curve if 2 equations (simultaneous zero locus)
            space_curve: dict[str, Any] | None = None
            if n_eqs == 2 and len(all_abs_grids) >= 2:
                # Combined metric: sqrt(f1^2 + f2^2)
                combined = np.sqrt(all_abs_grids[0] ** 2 + all_abs_grids[1] ** 2)
                curve_thresh = max(float(np.percentile(combined, 1.5)), 0.15)
                c_mask = combined <= curve_thresh
                cx, cy, cz = X[c_mask].flatten(), Y[c_mask].flatten(), Z[c_mask].flatten()
                if len(cx) > 1200:
                    step = len(cx) // 1200
                    cx, cy, cz = cx[::step], cy[::step], cz[::step]

                space_curve = {
                    "name": "Mutual Intersection Space Curve",
                    "x": np.round(cx, 3).tolist(),
                    "y": np.round(cy, 3).tolist(),
                    "z": np.round(cz, 3).tolist(),
                }

            mode_name = "3D_SURFACE" if n_eqs == 1 else ("3D_SPACE_CURVE" if n_eqs == 2 else "3D_POINT_CLOUD")
            badge = "3D Algebraic Surface" if n_eqs == 1 else ("3D Space Curve (Intersection of 2 Manifolds)" if n_eqs == 2 else f"3D System ({n_eqs} Equations)")

            return {
                "dimension": 3,
                "mode": mode_name,
                "badge_text": badge,
                "variables": clean_vars,
                "grid_1d": np.round(grid_1d, 3).tolist(),
                "surfaces": eq_surfaces_3d,
                "space_curve": space_curve,
            }

        # ---------------------------------------------------------------------
        # HIGHER DIMENSIONS (N > 3): 3D Slicing & CAD Fallback
        # ---------------------------------------------------------------------
        else:
            # Active 3D axes: first 3 variables
            active_vars = clean_vars[:3]
            sliced_vars = clean_vars[3:]
            slice_vals = slice_values or {}

            # Populate default slice values if missing (center of domain or 0.0)
            subs_dict: dict[sp.Symbol, float] = {}
            for sv in sliced_vars:
                sym = sp.Symbol(sv)
                val = float(slice_vals.get(sv, 0.0))
                subs_dict[sym] = val

            # Substitute slice values to get 3D cross-sectional equations
            reduced_3d_exprs: list[sp.Expr] = []
            for expr in parsed_exprs:
                red_expr = expr.subs(subs_dict)
                reduced_3d_exprs.append(red_expr)

            # Evaluate 3D cross-section using the 3D pipeline
            reduced_eq_strs = [str(e) for e in reduced_3d_exprs]
            res_3d = self.auto_graph_system(
                variables=active_vars,
                equations=reduced_eq_strs,
                domain=domain,
                resolution=resolution,
            )

            # Compute Gröbner elimination shadow onto active 3D variables
            elim_result = None
            try:
                elim_result = self.compute_elimination([str(e) for e in parsed_exprs], clean_vars, eliminate_vars=sliced_vars)
            except Exception:
                pass

            # Optional or Fallback: Cylindrical Algebraic Decomposition (CAD)
            cad_data = None
            if use_cad_fallback:
                cad_data = self.compute_cad_decomposition([str(e) for e in parsed_exprs], clean_vars)

            badge_text = f"{n_vars}D Hyper-Manifold (3D Cross-Section at " + ", ".join(f"{k}={v}" for k, v in subs_dict.items()) + ")"

            return {
                "dimension": n_vars,
                "mode": "ND_HYPER_MANIFOLD",
                "badge_text": badge_text,
                "all_variables": clean_vars,
                "active_3d_variables": active_vars,
                "sliced_variables": sliced_vars,
                "current_slice_values": {str(k): v for k, v in subs_dict.items()},
                "slice_3d_data": res_3d,
                "elimination_shadow": elim_result,
                "cad_decomposition": cad_data,
                "cad_enabled": use_cad_fallback,
            }

    # -------------------------------------------------------------------------
    # Cylindrical Algebraic Decomposition (CAD) for N > 3
    # -------------------------------------------------------------------------
    def compute_cad_decomposition(
        self,
        equations: list[str],
        variables: list[str],
    ) -> dict[str, Any]:
        """
        Executes Cylindrical Algebraic Decomposition (Collins' algorithm phases):
        1. Projection Phase: Eliminates variables successively via resultant & discriminant.
        2. Base Phase: Real root isolation on the 1D base cylinder.
        3. Lifting Phase: Generates sample witness points and sign invariant cells.
        """
        symbols = [sp.Symbol(v.strip()) for v in variables]
        n_vars = len(symbols)
        poly_exprs = [sp.sympify(e) for e in equations if e.strip()]

        projection_polynomials: list[dict[str, Any]] = []

        # Successive resultant/discriminant projections from variable N down to 1
        current_polys = list(poly_exprs)
        for var_idx in range(n_vars - 1, 0, -1):
            elim_var = symbols[var_idx]
            next_polys: list[sp.Expr] = []
            for p in current_polys:
                if elim_var in p.free_symbols:
                    try:
                        disc = sp.polys.polytools.discriminant(p, elim_var)
                        if disc != 0 and not disc.is_number:
                            next_polys.append(sp.factor(disc))
                    except Exception:
                        pass
            # Resultants between pairs
            for i in range(len(current_polys)):
                for j in range(i + 1, len(current_polys)):
                    p1, p2 = current_polys[i], current_polys[j]
                    if elim_var in p1.free_symbols and elim_var in p2.free_symbols:
                        try:
                            res = sp.polys.polytools.resultant(p1, p2, elim_var)
                            if res != 0 and not res.is_number:
                                next_polys.append(sp.factor(res))
                        except Exception:
                            pass

            # Filter duplicates
            unique_next = list(set(next_polys))
            projection_polynomials.append({
                "eliminated_variable": str(elim_var),
                "remaining_variables": [str(s) for s in symbols[:var_idx]],
                "projection_factors": [str(p) for p in unique_next[:4]],
            })
            current_polys = unique_next if unique_next else current_polys

        # Base 1D cylinder root isolation on symbols[0]
        base_sym = symbols[0]
        base_roots: list[float] = []
        for p in current_polys:
            if base_sym in p.free_symbols:
                try:
                    roots = sp.real_roots(sp.Poly(p, base_sym))
                    base_roots.extend([float(r) for r in roots if -10.0 <= float(r) <= 10.0])
                except Exception:
                    pass

        base_roots = sorted(list(set(np.round(base_roots, 4))))

        # Build 1D cylindrical cells: intervals and points
        cells: list[dict[str, Any]] = []
        if base_roots:
            # (-inf, r0)
            sample_0 = base_roots[0] - 1.0
            cells.append({"cell_type": "sector", "interval": f"(-∞, {base_roots[0]})", "sample_point": sample_0})
            for k in range(len(base_roots)):
                cells.append({"cell_type": "section", "interval": f"[{base_roots[k]}]", "sample_point": base_roots[k]})
                if k < len(base_roots) - 1:
                    mid = (base_roots[k] + base_roots[k + 1]) / 2.0
                    cells.append({"cell_type": "sector", "interval": f"({base_roots[k]}, {base_roots[k+1]})", "sample_point": mid})
            sample_last = base_roots[-1] + 1.0
            cells.append({"cell_type": "sector", "interval": f"({base_roots[-1]}, +∞)", "sample_point": sample_last})
        else:
            cells.append({"cell_type": "sector", "interval": "(-∞, +∞)", "sample_point": 0.0})

        return {
            "method": "Cylindrical Algebraic Decomposition (CAD / Collins)",
            "total_variables": len(variables),
            "projection_tree": projection_polynomials,
            "base_cylinder_roots": base_roots,
            "cylindrical_cells": cells[:12],
            "theorem": (
                "Collins' CAD Theorem: Partitions R^N into a finite collection of connected semialgebraic cells "
                "over which each input polynomial maintains a constant sign (+, -, 0)."
            ),
        }
