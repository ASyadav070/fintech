import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

x = sp.Symbol('x')
try:
    expr = parse_expr("__import__('os').system('ls')", local_dict={'x': x}, evaluate=False)
    print("Parsed:", expr)
except Exception as e:
    print("Error:", type(e), str(e))
