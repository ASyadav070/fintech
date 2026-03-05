"""
Module: numerical/bisection.py
Purpose: Strictly typed Bisection root-finding method implementation.
"""
from typing import Callable, Tuple, List, Dict, Any
from .utils import InvalidIntervalError, ConvergenceError


def bisection(
    f: Callable[[float], float],
    a: float,
    b: float,
    tol: float = 1e-6,
    max_iter: int = 100
) -> Tuple[float, List[Dict[str, Any]]]:
    """
    Approximates the root of a continuous function f(x) on the interval [a, b]
    using the Bisection method.
    
    Args:
        f: The function for which to find the root.
        a: The lower bound of the interval.
        b: The upper bound of the interval.
        tol: The error tolerance for convergence (default: 1e-6).
        max_iter: The maximum number of allowed iterations (default: 100).
        
    Returns:
        A tuple containing:
            - The estimated root (float)
            - A chronological list of iteration dictionaries detailing the steps.
            
    Raises:
        InvalidIntervalError: If f(a) and f(b) do not have opposite signs.
        ConvergenceError: If the maximum iterations are reached without converging.
    """
    
    # Early Return Pattern for Invalid Intervals
    fa = f(a)
    fb = f(b)
    
    if fa * fb >= 0:
        raise InvalidIntervalError(f"Root not guaranteed in interval [{a}, {b}]. f(a)={fa}, f(b)={fb} must have opposite signs.")
        
    log = []
    
    for i in range(1, max_iter + 1):
        c = (a + b) / 2.0
        fc = f(c)
        error = abs(b - a) / 2.0
        
        # Build the structured, untyped dictionary for the log
        iteration_data = {
            "step": i,
            "x": float(c),
            "fx": float(fc),
            "error": float(error)
        }
        log.append(iteration_data)
        
        # Check for convergence
        if error < tol or fc == 0.0:
            return float(c), log
            
        # Determine new bounds
        if fa * fc < 0:
            b = c
        else:
            a = c
            fa = fc
            
    # If the loop exhausts max_iter
    raise ConvergenceError(f"Bisection method failed to converge within {max_iter} iterations.")
