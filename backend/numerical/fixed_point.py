"""
Module: numerical/fixed_point.py
Purpose: Strictly typed Fixed-Point Iteration root-finding method implementation.
"""
from typing import Callable, Tuple, List, Dict, Any
import math
from .utils import ConvergenceError


def fixed_point(
    g: Callable[[float], float],
    x0: float,
    tol: float = 1e-6,
    max_iter: int = 100
) -> Tuple[float, List[Dict[str, Any]]]:
    """
    Approximates the root of an equation transformed into x = g(x) using Fixed-Point Iteration.
    
    Args:
        g: The iteration function, where the root satisfies x = g(x).
        x0: The initial guess for the root.
        tol: The error tolerance for convergence (default: 1e-6).
        max_iter: The maximum number of allowed iterations (default: 100).
        
    Returns:
        A tuple containing:
            - The estimated root (float)
            - A chronological list of iteration dictionaries detailing the steps. 
              Note: 'fx' in the log corresponds to g(x) - x, giving the residual error to 0.
            
    Raises:
        ConvergenceError: If the maximum iterations are reached without converging, or if 
                          the values explode bounds (>1e10) indicating rapid divergence.
    """
    log = []
    x = float(x0)
    
    for i in range(1, max_iter + 1):
        try:
            x_next = g(x)
            
            # Prevent python overflow before it happens if g(x) explodes
            if math.isinf(x_next) or math.isnan(x_next) or abs(x_next) > 1e10:
                raise OverflowError("Value exploding")
                
        except (OverflowError, ValueError) as e:
            # Catch explosive math (e.g. going out of bounds, doing math domain errors like sqrt(-1))
            raise ConvergenceError(f"Fixed-Point Iteration diverged rapidly at step {i} (x={x}). Exception: {str(e)}")
            
        # Calculate f(x) = x_next - x for consistent standard interface charting
        fx = x_next - x
        error = abs(x_next - x)
        
        iteration_data = {
            "step": i,
            "x": float(x),
            "fx": float(fx),
            "error": float(error)
        }
        log.append(iteration_data)
        
        if error < tol:
            return float(x_next), log
            
        x = x_next
        
    # If the loop exhausts max_iter
    raise ConvergenceError(f"Fixed-Point Iteration failed to converge within {max_iter} iterations.")
