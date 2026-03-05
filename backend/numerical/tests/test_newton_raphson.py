import pytest
from numerical.newton_raphson import newton_raphson
from numerical.utils import ConvergenceError, ZeroDerivativeError

def test_newton_raphson_basic_root():
    """Test rapid convergence on a simple polynomial: x^2 - 4 = 0"""
    # Root is at x=2 or x=-2
    def f(x):
        return x**2 - 4.0
        
    def df(x):
        return 2.0 * x
        
    root, log = newton_raphson(f, df, 3.0, tol=1e-5)
    
    assert isinstance(root, float)
    assert abs(root - 2.0) < 1e-4
    
    # Check log structure
    last_step = log[-1]
    assert "step" in last_step
    assert "x" in last_step
    assert "fx" in last_step
    assert "error" in last_step
    assert last_step["error"] < 1e-5

def test_newton_raphson_exact_root():
    """Test when the initial guess is exactly the root."""
    def f(x):
        return x - 3.0
        
    def df(x):
        return 1.0
        
    root, log = newton_raphson(f, df, 3.0) 
    
    assert root == 3.0
    assert len(log) == 1
    assert log[0]["fx"] == 0.0

def test_newton_raphson_zero_derivative():
    """Test early exception if derivative hits zero."""
    def f(x):
        return x**2 - 4.0
        
    def df(x):
        return 2.0 * x
        
    # Guessing x=0 means df=0 exactly
    with pytest.raises(ZeroDerivativeError) as exc_info:
        newton_raphson(f, df, 0.0)
        
    assert "divide by zero" in str(exc_info.value)

def test_newton_raphson_convergence_error():
    """Test exception when max_iter is exhausted."""
    # A function with a cycle: x^3 - 2x + 2 (notoriously oscillates near zero)
    # Easiest test is impossibly tight tolerance
    def f(x):
        return x**2 - 2.0
        
    def df(x):
        return 2.0 * x
        
    with pytest.raises(ConvergenceError) as exc_info:
        # Impossibly tight tolerance with very few iterations allowed
        newton_raphson(f, df, 10.0, tol=1e-15, max_iter=2)
        
    assert "failed to converge" in str(exc_info.value)
