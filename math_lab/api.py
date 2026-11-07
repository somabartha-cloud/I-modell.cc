"""
Hilbert-Gröbner Lab: FastAPI Router & Computational Endpoints.
"""

from __future__ import annotations

from typing import Any, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from math_lab.algebra_engine import AlgebraEngine
from math_lab.hilbert_engine import HilbertEngine

router = APIRouter(prefix="/api/math-lab", tags=["Math Lab"])
algebra_engine = AlgebraEngine()
hilbert_engine = HilbertEngine()


# -----------------------------------------------------------------------------
# Request Models
# -----------------------------------------------------------------------------
class BuchbergerRequest(BaseModel):
    polynomials: List[str] = Field(default_factory=lambda: ["x**2 + y**2 - 1", "x*y - 1/2"])
    variables: List[str] = Field(default_factory=lambda: ["x", "y"])
    order: str = "lex"
    max_steps: int = 30


class EliminationRequest(BaseModel):
    polynomials: List[str] = Field(default_factory=lambda: ["y - x**2", "z - x**3"])
    variables: List[str] = Field(default_factory=lambda: ["x", "y", "z"])
    eliminate_vars: List[str] = Field(default_factory=lambda: ["x"])


class QuotientRingRequest(BaseModel):
    polynomials: List[str] = Field(default_factory=lambda: ["x**2 + y**2 - 4", "x*y - 1"])
    variables: List[str] = Field(default_factory=lambda: ["x", "y"])
    order: str = "lex"
    max_degree: int = 5


class Variety3DRequest(BaseModel):
    poly_expr: str = "x**3 + y**3 + z**3 + 1 - (x + y + z + 1)**3"
    variables: List[str] = Field(default_factory=lambda: ["x", "y", "z"])
    domain: List[float] = Field(default_factory=lambda: [-2.0, 2.0])
    resolution: int = 30


class GramSchmidtRequest(BaseModel):
    basis_type: str = "monomials"
    num_functions: int = 5
    interval: List[float] = Field(default_factory=lambda: [-1.0, 1.0])


class ApproximationRequest(BaseModel):
    target_expr: str = "abs(x)"
    basis_family: str = "legendre"
    max_order: int = 8
    interval: List[float] = Field(default_factory=lambda: [-1.0, 1.0])


class DifferentialOperatorRequest(BaseModel):
    potential_type: str = "harmonic"
    v0: float = 20.0
    barrier_width: float = 0.8
    num_eigenvalues: int = 6
    domain: List[float] = Field(default_factory=lambda: [-4.0, 4.0])


class QuantumUncertaintyRequest(BaseModel):
    x0: float = 0.0
    p0: float = 2.0
    sigma: float = 0.8
    time_t: float = 0.0
    domain: List[float] = Field(default_factory=lambda: [-8.0, 8.0])


class QuotientHilbertBridgeRequest(BaseModel):
    monomial_basis: List[str] = Field(default_factory=lambda: ["1", "y", "y**2", "y**3"])
    variety_points: Optional[List[List[float]]] = None


# -----------------------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------------------
@router.get("/presets")
def get_presets() -> dict[str, Any]:
    """Retrieve all curated showcase presets for algebraic varieties and tutorials."""
    return {"presets": algebra_engine.PRESETS}


@router.post("/grobner/buchberger-steps")
def run_buchberger(req: BuchbergerRequest) -> dict[str, Any]:
    """Execute step-by-step Buchberger algorithm."""
    try:
        return algebra_engine.run_buchberger_detailed(
            poly_strings=req.polynomials,
            var_names=req.variables,
            order=req.order,
            max_steps=req.max_steps,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gröbner computation error: {str(e)}")


@router.post("/grobner/elimination")
def compute_elimination(req: EliminationRequest) -> dict[str, Any]:
    """Compute elimination ideal via lexicographic term ordering."""
    try:
        return algebra_engine.compute_elimination(
            poly_strings=req.polynomials,
            var_names=req.variables,
            eliminate_vars=req.eliminate_vars,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Elimination computation error: {str(e)}")


@router.post("/grobner/quotient-ring")
def compute_quotient_ring(req: QuotientRingRequest) -> dict[str, Any]:
    """Compute initial monomial ideal and standard monomial basis of quotient ring K[x]/I."""
    try:
        return algebra_engine.compute_quotient_ring_structure(
            poly_strings=req.polynomials,
            var_names=req.variables,
            order=req.order,
            max_degree=req.max_degree,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Quotient ring computation error: {str(e)}")


@router.post("/grobner/variety-3d")
def sample_variety_3d(req: Variety3DRequest) -> dict[str, Any]:
    """Sample implicit 3D polynomial variety for WebGL isosurfaces and contour slices."""
    try:
        return algebra_engine.sample_variety_3d(
            poly_expr_str=req.poly_expr,
            var_names=req.variables,
            domain=req.domain,
            resolution=req.resolution,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Variety 3D sampling error: {str(e)}")


@router.post("/hilbert/gram-schmidt")
def run_gram_schmidt(req: GramSchmidtRequest) -> dict[str, Any]:
    """Execute step-by-step Gram-Schmidt orthogonalization process in L²([a, b])."""
    try:
        return hilbert_engine.run_gram_schmidt(
            basis_type=req.basis_type,
            num_functions=req.num_functions,
            interval=req.interval,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gram-Schmidt computation error: {str(e)}")


@router.post("/hilbert/approximation")
def approximate_function(req: ApproximationRequest) -> dict[str, Any]:
    """Compute orthogonal series projection and Bessel/Parseval energy metrics."""
    try:
        return hilbert_engine.approximate_function(
            target_expr=req.target_expr,
            basis_family=req.basis_family,
            max_order=req.max_order,
            interval=req.interval,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Approximation computation error: {str(e)}")


@router.post("/hilbert/spectral-operator")
def solve_differential_operator(req: DifferentialOperatorRequest) -> dict[str, Any]:
    """Diagonalize 1D self-adjoint Schrödinger Hamiltonian and extract eigenfunctions."""
    try:
        return hilbert_engine.solve_differential_operator(
            potential_type=req.potential_type,
            v0=req.v0,
            barrier_width=req.barrier_width,
            num_eigenvalues=req.num_eigenvalues,
            domain=req.domain,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Differential operator error: {str(e)}")


@router.post("/hilbert/uncertainty-state")
def compute_quantum_uncertainty(req: QuantumUncertaintyRequest) -> dict[str, Any]:
    """Compute time-dependent wavepacket evolution and Heisenberg uncertainty gauge."""
    try:
        return hilbert_engine.compute_quantum_uncertainty(
            x0=req.x0,
            p0=req.p0,
            sigma=req.sigma,
            time_t=req.time_t,
            domain=req.domain,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Quantum uncertainty error: {str(e)}")


@router.post("/bridge/quotient-hilbert")
def compute_quotient_hilbert_bridge(req: QuotientHilbertBridgeRequest) -> dict[str, Any]:
    """Compute the Algebraic-Hilbert bridge via multiplication operators and Stickelberger spectrum."""
    try:
        return hilbert_engine.compute_quotient_hilbert_bridge(
            monomial_basis=req.monomial_basis,
            variety_points=req.variety_points,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Bridge computation error: {str(e)}")


# -----------------------------------------------------------------------------
# Auto-Graph Request Model & Endpoints
# -----------------------------------------------------------------------------
class AutoGraphRequest(BaseModel):
    variables: List[str] = Field(default_factory=lambda: ["x", "y"])
    equations: List[str] = Field(default_factory=lambda: ["x**2 + y**2 - 4", "x*y - 1"])
    slice_values: Optional[dict[str, float]] = None
    use_cad_fallback: bool = False
    domain: List[float] = Field(default_factory=lambda: [-3.0, 3.0])
    resolution: int = 28


@router.get("/auto-graph/presets")
def get_auto_graph_presets() -> dict[str, Any]:
    """Retrieve curated presets across 1D, 2D, 3D, and 4D/N>3 dimensions."""
    return {"presets": algebra_engine.AUTO_PRESETS}


@router.post("/auto-graph")
def auto_graph(req: AutoGraphRequest) -> dict[str, Any]:
    """Automatically detect dimension, classify variety type, and generate 1D/2D/3D/ND graph."""
    try:
        return algebra_engine.auto_graph_system(
            variables=req.variables,
            equations=req.equations,
            slice_values=req.slice_values,
            use_cad_fallback=req.use_cad_fallback,
            domain=req.domain,
            resolution=req.resolution,
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Auto-graph error: {str(e)}")
