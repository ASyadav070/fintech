"""
Module: numerical/secant.py
Purpose: Strictly typed Secant root-finding method implementation.
"""
from typing import Callable, Tuple, List, Dict, Any
from .utils import ConvergenceError


def secant(
    f: Callable[[float], float],
    x0: float,
    x1: float,
    tol: float = 1e-6,
    max_iter: int = 100
) -> Tuple[float, List[Dict[str, Any]]]:
    """
    Approximates the root of a continuous function f(x) using the Secant method.
    
    Args:
        f: The function for which to find the root.
        x0: The first initial guess.
        x1: The second initial guess.
        tol: The error tolerance for convergence (default: 1e-6).
        max_iter: The maximum number of allowed iterations (default: 100).
        
    Returns:
        A tuple containing:
            - The estimated root (float)
            - A chronological list of iteration dictionaries detailing the steps.
            
    Raises:
        ConvergenceError: If division by zero occurs (horizontal secant line) or 
                          if maximum iterations are reached without converging.
    """
    log = []
    
    # Ensure inputs are floats
    x0 = float(x0)
    x1 = float(x1)
    
    for i in range(1, max_iter + 1):
        fx0 = f(x0)
        fx1 = f(x1)
        
        # We define error as the step size
        error = abs(x1 - x0)
        
        iteration_data = {
            "step": i,
            "x": float(x1),
            "fx": float(fx1),
            "error": float(error)
        }
        log.append(iteration_data)
        
        # Check for convergence based on function value approaching 0
        if abs(fx1) < tol:
            return float(x1), log
            
        # Check for horizontal secant line to prevent Division by Zero
        df_approx = fx1 - fx0
        if abs(df_approx) < 1e-12:
            raise ConvergenceError(f"Horizontal secant line detected (f_diff={df_approx}) at x={x1}. Cannot divide by zero.")
            
        # Secant Step
        x_next = x1 - fx1 * (x1 - x0) / df_approx
        
        x0 = x1
        x1 = x_next
        
    # If the loop exhausts max_iter
    raise ConvergenceError(f"Secant method failed to converge within {max_iter} iterations.")
