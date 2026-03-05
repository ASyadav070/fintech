"""
Module: numerical/utils.py
Purpose: Shared helpers for numerical computations.
"""

class NumericalError(Exception):
    """Base exception for all numerical computation failures."""
    pass

class ConvergenceError(NumericalError):
    """Raised when a root-finding method fails to converge."""
    pass

class InvalidIntervalError(NumericalError):
    """Raised when f(a)*f(b) >= 0 (no guaranteed root in interval)."""
    pass

class ZeroDerivativeError(NumericalError):
    """Raised when Newton-Raphson encounters f'(x) ≈ 0."""
    pass

class EquationParseError(NumericalError):
    """Raised when parsing user-provided mathematical strings fails."""
    pass
