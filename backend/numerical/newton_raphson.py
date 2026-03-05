"""
Module: numerical/newton_raphson.py
Purpose: Strictly typed Newton-Raphson root-finding method implementation.
"""
from typing import Callable, Tuple, List, Dict, Any
from .utils import ConvergenceError, ZeroDerivativeError


def newton_raphson(
    f: Callable[[float], float],
    df: Callable[[float], float],
    x0: float,
    tol: float = 1e-6,
    max_iter: int = 100
) -> Tuple[float, List[Dict[str, Any]]]:
    """
    Approximates the root of a differentiable function f(x) using the Newton-Raphson method.
    
    Args:
        f: The function for which to find the root.
        df: The analytical derivative of the function, f'(x).
        x0: The initial guess for the root.
        tol: The error tolerance for convergence (default: 1e-6).
        max_iter: The maximum number of allowed iterations (default: 100).
        
    Returns:
        A tuple containing:
            - The estimated root (float)
            - A chronological list of iteration dictionaries detailing the steps.
            
    Raises:
        ZeroDerivativeError: If the derivative evaluates to a value close to zero (< 1e-12).
        ConvergenceError: If the maximum iterations are reached without converging.
    """
    
    log = []
    x = float(x0)
    
    for i in range(1, max_iter + 1):
        fx = f(x)
        dfx = df(x)
        error = abs(fx)  # Convergence based on function value approaching zero
        
        # Log structure matching conventions
        iteration_data = {
            "step": i,
            "x": float(x),
            "fx": float(fx),
            "error": float(error)
        }
        log.append(iteration_data)
        
        # Check for convergence
        if error < tol:
            return float(x), log
            
        # Check for horizontal tangent to prevent Division by Zero
        if abs(dfx) < 1e-12:
            raise ZeroDerivativeError(f"Derivative evaluated to near-zero ({dfx}) at x={x}. Cannot divide by zero.")
            
        # Newton-Raphson Step
        x = x - (fx / dfx)
        
    # If the loop exhausts max_iter
    raise ConvergenceError(f"Newton-Raphson method failed to converge within {max_iter} iterations.")
