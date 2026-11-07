r"""
Hilbert-Gröbner Lab: Vectorized L² Hilbert Space, Operator Theory, & Quantum Visualizer.

Implements:
1. L²([a, b]) Hilbert Space metrics, inner products <f, g>, norms ||f||, Cauchy-Schwarz
2. Interactive Step-by-Step Gram-Schmidt Orthogonalization Process
3. Orthogonal Basis Expansions (Legendre, Chebyshev, Fourier, Morlet Wavelets) & Parseval Identity
4. Spectral Theory of Self-Adjoint Differential Operators (1D Schrödinger Hamiltonian)
5. Quantum State Vector & Heisenberg Uncertainty Visualizer (Delta x * Delta p >= hbar / 2)
6. The Algebraic-Hilbert Bridge (Quotient Ring C[x]/I with inner product, Gram matrix, & multiplication operators)
"""

from __future__ import annotations

import math
from typing import Any, Callable

import numpy as np
from scipy import special
from scipy.linalg import eigh


class HilbertEngine:
    """Computational Engine for L² Hilbert Space, Operator Spectra, and Wavefunction Dynamics."""

    def __init__(self, default_points: int = 400) -> None:
        self.default_points = default_points

    # -------------------------------------------------------------------------
    # Core L² Inner Products, Norms, & Metrics
    # -------------------------------------------------------------------------
    @staticmethod
    def inner_product(
        f: np.ndarray,
        g: np.ndarray,
        dx: float,
        weight: np.ndarray | None = None,
    ) -> float:
        r"""
        Computes the L² inner product:
        \langle f, g \rangle_w = \int_a^b f(x) \overline{g(x)} w(x) dx
        using Simpson's composite rule.
        """
        w = 1.0 if weight is None else weight
        integrand = np.real(f * np.conj(g) * w)
        # Numerical integration via Simpson's rule if odd number of points, else trapezoid
        n = len(integrand)
        if n % 2 == 1 and n >= 3:
            # Simpson's 1/3 rule
            simpson_weights = np.ones(n)
            simpson_weights[1:-1:2] = 4.0
            simpson_weights[2:-2:2] = 2.0
            return float((dx / 3.0) * np.sum(integrand * simpson_weights))
        return float(np.trapezoid(integrand, dx=dx))

    @staticmethod
    def norm(f: np.ndarray, dx: float, weight: np.ndarray | None = None) -> float:
        r"""Induced norm ||f|| = \sqrt{\langle f, f \rangle}."""
        val = HilbertEngine.inner_product(f, f, dx, weight)
        return float(np.sqrt(max(val, 0.0)))

    # -------------------------------------------------------------------------
    # Step-by-Step Gram-Schmidt Orthogonalization
    # -------------------------------------------------------------------------
    def run_gram_schmidt(
        self,
        basis_type: str = "monomials",
        num_functions: int = 5,
        interval: list[float] = [-1.0, 1.0],
    ) -> dict[str, Any]:
        """
        Executes the Gram-Schmidt orthogonalization step-by-step on L²([a, b]).
        For monomials 1, x, x², x³, ... this generates the Legendre polynomials!
        """
        a, b = interval[0], interval[1]
        x = np.linspace(a, b, self.default_points)
        dx = float(x[1] - x[0])

        # Generate initial linearly independent set {v_1, ..., v_m}
        v_list: list[np.ndarray] = []
        v_names: list[str] = []
        v_latex: list[str] = []

        if basis_type == "monomials":
            for k in range(num_functions):
                v_list.append(x**k)
                v_names.append(f"x^{k}" if k > 1 else ("x" if k == 1 else "1"))
                v_latex.append(f"x^{{{k}}}" if k > 1 else ("x" if k == 1 else "1"))
        elif basis_type == "exponentials":
            for k in range(1, num_functions + 1):
                v_list.append(np.exp(-k * (x - a) / (b - a)))
                v_names.append(f"e^{{-{k}t}}")
                v_latex.append(f"e^{{-{k}t}}")
        elif basis_type == "shifted_gaussian":
            centers = np.linspace(a * 0.7, b * 0.7, num_functions)
            for k, c in enumerate(centers):
                v_list.append(np.exp(-4.0 * (x - c) ** 2))
                v_names.append(f"G_{{{k + 1}}}(x)")
                v_latex.append(f"\\exp(-4(x - {c:.2f})^2)")
        else:
            # Trigonometric mixed
            for k in range(num_functions):
                fn = np.sin((k + 1) * x) if k % 2 == 0 else np.cos((k + 1) * x)
                v_list.append(fn)
                v_names.append(f"trig_{{{k}}}(x)")
                v_latex.append(f"\\phi_{{{k}}}(x)")

        e_orthonormal: list[np.ndarray] = []
        steps_log: list[dict[str, Any]] = []

        for k in range(len(v_list)):
            v_k = v_list[k]
            # Projection onto span(e_1, ..., e_{k-1})
            proj_k = np.zeros_like(x)
            proj_coeffs: list[float] = []

            for j in range(k):
                coeff = self.inner_product(v_k, e_orthonormal[j], dx)
                proj_coeffs.append(round(coeff, 5))
                proj_k += coeff * e_orthonormal[j]

            # Orthogonal vector u_k = v_k - proj_k
            u_k = v_k - proj_k
            u_norm = self.norm(u_k, dx)

            if u_norm < 1e-9:
                # Linearly dependent function
                break

            e_k = u_k / u_norm
            e_orthonormal.append(e_k)

            steps_log.append({
                "step": k + 1,
                "input_function": v_names[k],
                "input_latex": v_latex[k],
                "projection_coefficients": proj_coeffs,
                "orthogonal_norm": round(u_norm, 5),
                "u_k_curve": np.round(u_k, 4).tolist(),
                "e_k_curve": np.round(e_k, 4).tolist(),
                "formula_latex": (
                    f"e_{{{k + 1}}}(x) = \\frac{{v_{{{k + 1}}} - \\sum_{{j=1}}^{{{k}}} "
                    f"\\langle v_{{{k + 1}}}, e_j \\rangle e_j}}{{\\|u_{{{k + 1}}}\\|}}"
                ),
            })

        # Build Gram matrix to verify orthogonality: <e_i, e_j> = delta_ij
        m = len(e_orthonormal)
        gram_matrix = np.zeros((m, m))
        for i in range(m):
            for j in range(m):
                gram_matrix[i, j] = self.inner_product(e_orthonormal[i], e_orthonormal[j], dx)

        return {
            "basis_type": basis_type,
            "interval": [a, b],
            "x_grid": np.round(x, 4).tolist(),
            "steps": steps_log,
            "gram_matrix": np.round(gram_matrix, 5).tolist(),
            "orthonormal_curves": [np.round(e, 4).tolist() for e in e_orthonormal],
            "theorem": (
                "Gram-Schmidt Theorem: Any countable linearly independent subset of a Hilbert space "
                "can be converted into an orthonormal basis spanning the same subspace."
            ),
        }

    # -------------------------------------------------------------------------
    # Orthogonal Basis Expansion & Function Approximation
    # -------------------------------------------------------------------------
    def approximate_function(
        self,
        target_expr: str = "abs(x)",
        basis_family: str = "legendre",
        max_order: int = 8,
        interval: list[float] = [-1.0, 1.0],
    ) -> dict[str, Any]:
        """
        Projects a target function f(x) onto an orthogonal basis in L²([a, b]),
        illustrating Bessel's Inequality and Parseval's Identity.
        """
        a, b = interval[0], interval[1]
        x = np.linspace(a, b, self.default_points)
        dx = float(x[1] - x[0])

        # Evaluate target function
        safe_dict = {
            "x": x,
            "np": np,
            "sin": np.sin,
            "cos": np.cos,
            "exp": np.exp,
            "abs": np.abs,
            "sign": np.sign,
            "sqrt": np.sqrt,
            "pi": np.pi,
        }
        try:
            f_target = eval(target_expr, {"__builtins__": {}}, safe_dict)
            if np.isscalar(f_target):
                f_target = np.full_like(x, float(f_target))
        except Exception:
            f_target = np.abs(x)

        norm_f = self.norm(f_target, dx)
        energy_total = norm_f**2

        basis_funcs: list[np.ndarray] = []
        basis_labels: list[str] = []
        basis_latex: list[str] = []

        if basis_family == "legendre":
            # Normalized Legendre polynomials on [-1, 1]
            for n in range(max_order + 1):
                p_n = special.legendre(n)(x)
                # Legendre norm is sqrt(2 / (2n + 1))
                p_n_normed = p_n / np.sqrt(2.0 / (2.0 * n + 1.0))
                basis_funcs.append(p_n_normed)
                basis_labels.append(f"P_{n}(x)")
                basis_latex.append(f"\\widetilde{{P}}_{{{n}}}(x)")

        elif basis_family == "chebyshev":
            # Chebyshev polynomials T_n(x)
            for n in range(max_order + 1):
                t_n = np.cos(n * np.arccos(np.clip(x, -1.0, 1.0)))
                norm_t = self.norm(t_n, dx)
                basis_funcs.append(t_n / (norm_t if norm_t > 1e-9 else 1.0))
                basis_labels.append(f"T_{n}(x)")
                basis_latex.append(f"\\widetilde{{T}}_{{{n}}}(x)")

        elif basis_family == "fourier":
            # Standard Fourier trigonometric basis on [-pi, pi]
            basis_funcs.append(np.full_like(x, 1.0 / np.sqrt(b - a)))
            basis_labels.append("1/sqrt(L)")
            basis_latex.append("\\frac{1}{\\sqrt{L}}")
            for k in range(1, (max_order // 2) + 1):
                c_k = np.sqrt(2.0 / (b - a)) * np.cos(2.0 * np.pi * k * (x - a) / (b - a))
                s_k = np.sqrt(2.0 / (b - a)) * np.sin(2.0 * np.pi * k * (x - a) / (b - a))
                basis_funcs.extend([c_k, s_k])
                basis_labels.extend([f"cos({k}ωx)", f"sin({k}ωx)"])
                basis_latex.extend([f"\\cos({k}\\omega x)", f"\\sin({k}\\omega x)"])

        else:
            # Morlet Wavelets at different scales & translations
            for k in range(max_order + 1):
                scale = 0.3 + 0.15 * k
                center = a + (b - a) * (k / max(max_order, 1))
                morlet = np.exp(-((x - center) ** 2) / (2.0 * scale**2)) * np.cos(6.0 * (x - center) / scale)
                norm_m = self.norm(morlet, dx)
                basis_funcs.append(morlet / (norm_m if norm_m > 1e-9 else 1.0))
                basis_labels.append(f"ψ_{k}(x)")
                basis_latex.append(f"\\psi_{{{k}}}(x)")

        # Compute projection coefficients c_k = <f, \phi_k>
        coefficients: list[float] = []
        partial_sums: list[list[float]] = []
        cumulative_energy: list[float] = []

        current_approx = np.zeros_like(x)
        running_energy = 0.0

        for phi in basis_funcs:
            c_k = self.inner_product(f_target, phi, dx)
            coefficients.append(round(c_k, 5))
            current_approx = current_approx + c_k * phi
            running_energy += c_k**2
            partial_sums.append(np.round(current_approx, 4).tolist())
            cumulative_energy.append(round(running_energy, 5))

        residual = f_target - current_approx
        residual_norm = self.norm(residual, dx)

        return {
            "target_expr": target_expr,
            "basis_family": basis_family,
            "interval": [a, b],
            "x_grid": np.round(x, 4).tolist(),
            "target_curve": np.round(f_target, 4).tolist(),
            "coefficients": coefficients,
            "basis_labels": basis_labels,
            "basis_latex": basis_latex,
            "partial_approximations": partial_sums,
            "final_approximation": np.round(current_approx, 4).tolist(),
            "residual_curve": np.round(residual, 4).tolist(),
            "residual_norm_L2": round(residual_norm, 5),
            "target_energy_L2": round(energy_total, 5),
            "reconstructed_energy": round(running_energy, 5),
            "energy_ratio_pct": round((running_energy / max(energy_total, 1e-9)) * 100.0, 2),
            "bessel_parseval_note": (
                f"Parseval Identity: ||f||² = {energy_total:.4f} ≈ ∑ |c_k|² = {running_energy:.4f} "
                f"(Energy captured: {((running_energy / max(energy_total, 1e-9)) * 100.0):.1f}%)"
            ),
        }

    # -------------------------------------------------------------------------
    # Spectral Theory & Differential Operators (1D Schrödinger Operator)
    # -------------------------------------------------------------------------
    def solve_differential_operator(
        self,
        potential_type: str = "harmonic",
        v0: float = 20.0,
        barrier_width: float = 0.8,
        num_eigenvalues: int = 6,
        domain: list[float] = [-4.0, 4.0],
        points: int = 350,
    ) -> dict[str, Any]:
        r"""
        Solves the self-adjoint differential operator eigenvalue problem:
        H \psi_n(x) = \left( -\frac{\hbar^2}{2m} \frac{d^2}{dx^2} + V(x) \right) \psi_n(x) = E_n \psi_n(x)
        via 2nd-order finite differences on L²([a, b]).
        """
        a, b = domain[0], domain[1]
        x = np.linspace(a, b, points)
        dx = float(x[1] - x[0])

        # Construct potential V(x)
        if potential_type == "harmonic":
            V = 0.5 * (v0 / 5.0) * x**2
            pot_latex = "V(x) = \\frac{1}{2} k x^2"
        elif potential_type == "finite_well":
            V = np.where(np.abs(x) < barrier_width, 0.0, v0)
            pot_latex = "V(x) = \\begin{cases} 0 & |x| < w \\\\ V_0 & |x| \\ge w \\end{cases}"
        elif potential_type == "double_well":
            # Classic quartic double well: V(x) = lambda * (x^2 - a^2)^2
            shift = barrier_width
            V = (v0 / 10.0) * (x**2 - shift**2) ** 2
            pot_latex = "V(x) = \\lambda (x^2 - a^2)^2"
        elif potential_type == "periodic_lattice":
            # Kronig-Penney style periodic cosine potential
            k_lat = 4.0 * np.pi / (b - a)
            V = v0 * np.cos(k_lat * x) ** 2
            pot_latex = "V(x) = V_0 \\cos^2(k x)"
        else:
            V = 0.5 * x**2
            pot_latex = "V(x) = \\frac{1}{2} x^2"

        # Kinetic energy matrix: T = - (1 / (2 * dx^2)) * [diagonal -2, super/sub 1]
        # (Using natural units hbar = 1, m = 1)
        diag = (1.0 / (dx**2)) + V
        off_diag = (-0.5 / (dx**2)) * np.ones(points - 1)

        # Tridiagonal symmetric solver
        eigenvals, eigenvecs = eigh(
            np.diag(diag) + np.diag(off_diag, 1) + np.diag(off_diag, -1),
            subset_by_index=[0, num_eigenvalues - 1],
        )

        eigenfunctions: list[list[float]] = []
        densities: list[list[float]] = []

        for n in range(num_eigenvalues):
            psi = eigenvecs[:, n]
            # Normalize in L² space: \int |\psi|^2 dx = 1
            norm_psi = np.sqrt(np.trapezoid(psi**2, dx=dx))
            psi_normed = psi / (norm_psi if norm_psi > 1e-9 else 1.0)

            # Ensure consistent positive sign at maximum
            if np.max(psi_normed) < np.abs(np.min(psi_normed)):
                psi_normed = -psi_normed

            eigenfunctions.append(np.round(psi_normed, 4).tolist())
            densities.append(np.round(psi_normed**2, 5).tolist())

        return {
            "potential_type": potential_type,
            "potential_latex": pot_latex,
            "domain": [a, b],
            "x_grid": np.round(x, 3).tolist(),
            "potential_curve": np.round(V, 3).tolist(),
            "eigenvalues": np.round(eigenvals, 4).tolist(),
            "eigenfunctions": eigenfunctions,
            "probability_densities": densities,
            "theorem": (
                "Spectral Theorem: Self-adjoint operators on Hilbert spaces have purely real spectra "
                "and admit an orthonormal basis of eigenfunctions."
            ),
        }

    # -------------------------------------------------------------------------
    # Quantum State Vector & Heisenberg Uncertainty Visualizer
    # -------------------------------------------------------------------------
    def compute_quantum_uncertainty(
        self,
        x0: float = 0.0,
        p0: float = 2.0,
        sigma: float = 0.8,
        time_t: float = 0.0,
        domain: list[float] = [-8.0, 8.0],
        points: int = 512,
    ) -> dict[str, Any]:
        r"""
        Visualizes a minimum-uncertainty Gaussian wavepacket in position and momentum Hilbert space,
        verifying the Heisenberg Uncertainty Principle: \Delta x \cdot \Delta p \ge \hbar / 2.
        """
        a, b = domain[0], domain[1]
        x = np.linspace(a, b, points)
        dx = float(x[1] - x[0])
        hbar = 1.0
        m = 1.0

        # Time-evolved Gaussian wave packet in free space / harmonic trap
        # Width evolution: sigma(t) = sigma_0 * sqrt(1 + (hbar * t / (2 m sigma_0^2))^2)
        dispersion_factor = (hbar * time_t) / (2.0 * m * sigma**2)
        sigma_t = sigma * np.sqrt(1.0 + dispersion_factor**2)

        # Center trajectories
        x_center = x0 + (p0 / m) * time_t

        # Wavefunction psi(x, t)
        phase = (p0 * (x - x_center) / hbar) + (dispersion_factor * (x - x_center) ** 2) / (2.0 * sigma_t**2)
        envelope = (1.0 / (np.pi * sigma_t**2)) ** 0.25 * np.exp(-((x - x_center) ** 2) / (2.0 * sigma_t**2))
        psi_x = envelope * np.exp(1j * phase)

        # Position probability density P(x) = |\psi(x)|^2
        prob_x = np.abs(psi_x) ** 2
        norm_x = np.trapezoid(prob_x, dx=dx)
        prob_x = prob_x / norm_x

        # Expectation values in position space
        exp_x = float(np.trapezoid(x * prob_x, dx=dx))
        exp_x2 = float(np.trapezoid(x**2 * prob_x, dx=dx))
        var_x = max(exp_x2 - exp_x**2, 1e-12)
        delta_x = float(np.sqrt(var_x))

        # Momentum space wavefunction via discrete Fourier transform
        # p_grid centered around p0
        p_grid = 2.0 * np.pi * hbar * np.fft.fftfreq(points, d=dx)
        p_grid = np.fft.fftshift(p_grid)
        dp = float(p_grid[1] - p_grid[0])

        psi_p = np.fft.fftshift(np.fft.fft(psi_x)) * (dx / np.sqrt(2.0 * np.pi * hbar))
        prob_p = np.abs(psi_p) ** 2
        norm_p = np.trapezoid(prob_p, dx=dp)
        prob_p = prob_p / (norm_p if norm_p > 1e-9 else 1.0)

        # Expectation values in momentum space
        exp_p = float(np.trapezoid(p_grid * prob_p, dx=dp))
        exp_p2 = float(np.trapezoid(p_grid**2 * prob_p, dx=dp))
        var_p = max(exp_p2 - exp_p**2, 1e-12)
        delta_p = float(np.sqrt(var_p))

        # Uncertainty product
        uncertainty_product = delta_x * delta_p
        hbar_half = hbar / 2.0
        is_minimum_packet = abs(uncertainty_product - hbar_half) < 0.05

        return {
            "time_t": time_t,
            "x_grid": np.round(x, 3).tolist(),
            "psi_real": np.round(np.real(psi_x), 4).tolist(),
            "psi_imag": np.round(np.imag(psi_x), 4).tolist(),
            "probability_x": np.round(prob_x, 5).tolist(),
            "p_grid": np.round(p_grid, 3).tolist(),
            "probability_p": np.round(prob_p, 5).tolist(),
            "expectation_x": round(exp_x, 4),
            "delta_x": round(delta_x, 4),
            "expectation_p": round(exp_p, 4),
            "delta_p": round(delta_p, 4),
            "uncertainty_product": round(uncertainty_product, 4),
            "theoretical_bound": hbar_half,
            "ratio_to_bound": round(uncertainty_product / hbar_half, 3),
            "is_minimum_packet": is_minimum_packet,
            "theorem": (
                f"Heisenberg-Kennard Inequality: Δx · Δp = {uncertainty_product:.4f} ≥ ℏ/2 = 0.5000. "
                f"At t=0, the Gaussian packet achieves the exact minimum quantum uncertainty bound!"
            ),
        }

    # -------------------------------------------------------------------------
    # The Algebraic-Hilbert Bridge: Quotient Ring C[x, y]/I as a Hilbert Space
    # -------------------------------------------------------------------------
    def compute_quotient_hilbert_bridge(
        self,
        monomial_basis: list[str] = ["1", "y", "y**2", "y**3"],
        variety_points: list[list[float]] | None = None,
    ) -> dict[str, Any]:
        r"""
        Constructs a finite-dimensional Hilbert space \mathcal{H} on the polynomial quotient ring
        \mathbb{C}[x_1, \dots, x_n] / I.

        Endows \mathcal{H} with the canonical discrete trace inner product over variety roots V(I):
        \langle p, q \rangle = \sum_{z \in V(I)} p(z) \overline{q(z)}

        Computes the Gram Matrix G_{ij} and multiplication operator matrices M_{x_k}, whose
        eigenvalues recover the coordinates of the variety (Stickelberger's Theorem).
        """
        # Default roots for x^2 + y^2 = 4, xy = 1
        # Roots: y^4 - 4y^2 + 1 = 0 => y^2 = 2 +- sqrt(3)
        if variety_points is None:
            # 4 real roots of circle-hyperbola system
            s3 = np.sqrt(3.0)
            y1 = np.sqrt(2.0 + s3)
            y2 = -y1
            y3 = np.sqrt(2.0 - s3)
            y4 = -y3
            variety_points = [
                [1.0 / y1, y1],
                [1.0 / y2, y2],
                [1.0 / y3, y3],
                [1.0 / y4, y4],
            ]

        pts = np.asarray(variety_points, dtype=float)
        d = len(monomial_basis)
        n_pts = len(pts)

        # Evaluate standard monomials on variety points: Matrix V_{p, m} = m(z_p)
        eval_matrix = np.zeros((n_pts, d))
        for p_idx, (xv, yv) in enumerate(pts):
            for m_idx, m_str in enumerate(monomial_basis):
                val = eval(m_str, {"x": xv, "y": yv, "np": np})
                eval_matrix[p_idx, m_idx] = val

        # Gram matrix: G = eval_matrix.T @ eval_matrix
        # G_{ij} = sum_{p} m_i(z_p) * m_j(z_p)
        gram_matrix = eval_matrix.T @ eval_matrix

        # Multiplication operator matrix M_y in the standard basis
        # In monomial basis [1, y, y^2, y^3], M_y shifts indices: 1->y, y->y^2, y^2->y^3, y^3->(4y^2 - 1)
        # Using least squares / coordinate mapping: M_y = (eval_matrix)^+ @ (diag(y_coords) @ eval_matrix)
        y_coords = pts[:, 1]
        m_y_matrix = np.linalg.pinv(eval_matrix) @ (np.diag(y_coords) @ eval_matrix)

        # Eigenvalues of multiplication operator
        eigenvals_my, _ = np.linalg.eig(m_y_matrix)
        sorted_eigenvals = np.sort(np.real(eigenvals_my))
        sorted_variety_y = np.sort(y_coords)

        return {
            "monomial_basis": monomial_basis,
            "dimension": d,
            "variety_points": np.round(pts, 4).tolist(),
            "gram_matrix": np.round(gram_matrix, 4).tolist(),
            "multiplication_operator_My": np.round(m_y_matrix, 4).tolist(),
            "operator_eigenvalues": np.round(sorted_eigenvals, 4).tolist(),
            "variety_y_coordinates": np.round(sorted_variety_y, 4).tolist(),
            "eigenvalue_error": round(float(np.max(np.abs(sorted_eigenvals - sorted_variety_y))), 6),
            "stickelberger_theorem": (
                "Stickelberger's Theorem: The linear multiplication operator M_f on the finite-dimensional "
                "Hilbert space C[x]/I has eigenvalues precisely equal to the values of f on the variety V(I). "
                "Algebraic geometry and operator spectral theory coincide!"
            ),
        }
