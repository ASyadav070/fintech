"""
Module: numerical/profit_models.py
Purpose: Strictly typed SymPy equation parsing mapping revenue and cost to profit functions.
"""
from typing import Callable, Tuple
import sympy as sp
from sympy.core.sympify import SympifyError

from .utils import EquationParseError

def build_profit_function(
    revenue_eq_str: str, 
    cost_eq_str: str
) -> Tuple[Callable[[float], float], Callable[[float], float]]:
    """
    Parses string equations for Revenue and Cost, returning fast functional representations 
    of Profit and Marginal Profit (its derivative) for numerical engine consumption.
    
    Profit(x) = Revenue(x) - Cost(x)
    
    Args:
        revenue_eq_str: The string representation of the Revenue function (e.g., "150*x").
        cost_eq_str: The string representation of the Cost function (e.g., "50*x + 10000").
        
    Returns:
        A tuple containing:
            - f: Callable Profit(x) function returning a float.
            - df: Callable MarginalProfit(x) [derivative] function returning a float.
            
    Raises:
        EquationParseError: If either string contains invalid mathematical syntax, unknown variables,
                            or malicious injection attempts.
    """
    if not revenue_eq_str or not cost_eq_str:
        raise EquationParseError("Revenue and Cost equations cannot be empty.")
        
    import re
    ALLOWED_FUNCTIONS = {'sin', 'cos', 'tan', 'exp', 'log', 'sqrt', 'pi', 'E'}
    
    for eq_str in (revenue_eq_str, cost_eq_str):
        # Find all alphabetic words (like 'x', 'sin', '__import__')
        words = set(re.findall(r'[A-Za-z_]+', eq_str))
        for word in words:
            if word != 'x' and word not in ALLOWED_FUNCTIONS:
                raise EquationParseError(f"Invalid variable or function detected: '{word}'")

    x = sp.Symbol('x')
    
    # We restrict locals/globals strictly to sympy mathematical domain
    local_dict = {'x': x}
    
    try:
        # Evaluate safely without builtins, allowing only 'x'
        rev_expr = sp.sympify(revenue_eq_str, locals=local_dict, evaluate=True)
        cost_expr = sp.sympify(cost_eq_str, locals=local_dict, evaluate=True)
    except (SympifyError, TypeError, ValueError, SyntaxError) as e:
        raise EquationParseError(f"Failed to parse equation: {str(e)}")
        
    # Check that ONLY the symbol 'x' is present to prevent 'x + y' type inputs
    for expr in (rev_expr, cost_expr):
        if hasattr(expr, 'free_symbols'):
            symbols = expr.free_symbols
            if not symbols.issubset({x}):
                invalid_syms = symbols - {x}
                sym_names = ", ".join(str(s) for s in invalid_syms)
                raise EquationParseError(f"Invalid variables detected: {sym_names}. Only 'x' is permitted.")

    # Calculate Profit expression
    profit_expr = rev_expr - cost_expr
    
    # Calculate Marginal Profit expression (derivative)
    profit_diff = sp.diff(profit_expr, x)
    
    # Compile directly to fast native python Callables evaluating to floats
    try:
        # 'math' uses standard python math functions instead of sympy objects for massive speedups
        f_lambdify = sp.lambdify(x, profit_expr, 'math')
        df_lambdify = sp.lambdify(x, profit_diff, 'math')
        
        # Wrap to enforce float casting
        def f_callable(val: float) -> float:
            return float(f_lambdify(val))
            
        def df_callable(val: float) -> float:
            return float(df_lambdify(val))
            
        return f_callable, df_callable
        
    except Exception as e:
        raise EquationParseError(f"Failed to compile equation into executable function: {str(e)}")
