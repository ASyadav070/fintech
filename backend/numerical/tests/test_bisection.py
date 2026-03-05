import pytest
from numerical.bisection import bisection
from numerical.utils import InvalidIntervalError, ConvergenceError

def test_bisection_basic_root():
    """Test convergence on a simple polynomial: x^2 - 4 = 0"""
    # Root is at x=2 or x=-2
    def f(x):
        return x**2 - 4.0
        
    root, log = bisection(f, 0.0, 5.0, tol=1e-5)
    
    assert isinstance(root, float)
    assert abs(root - 2.0) < 1e-4
    assert len(log) > 0
    
    # Check log structure
    last_step = log[-1]
    assert "step" in last_step
    assert "x" in last_step
    assert "fx" in last_step
    assert "error" in last_step
    assert last_step["error"] < 1e-5 or last_step["fx"] == 0.0

def test_bisection_exact_root():
    """Test when the midpoint lands exactly on the root."""
    def f(x):
        return x - 3.0
        
    root, log = bisection(f, 0.0, 6.0) # Midpoint is exactly 3.0 on first step
    
    assert root == 3.0
    assert len(log) == 1
    assert log[0]["fx"] == 0.0

def test_bisection_invalid_interval():
    """Test early return / exception if f(a) * f(b) >= 0"""
    def f(x):
        return x**2   # Always positive
        
    with pytest.raises(InvalidIntervalError) as exc_info:
        bisection(f, -1.0, 1.0)
        
    assert "opposite signs" in str(exc_info.value)

def test_bisection_convergence_error():
    """Test exception when max_iter is exhausted before tolerance is met."""
    def f(x):
        return x**3 - x - 2.0
        
    with pytest.raises(ConvergenceError) as exc_info:
        # Impossibly tight tolerance with very few iterations allowed
        bisection(f, 1.0, 2.0, tol=1e-15, max_iter=3)
        
    assert "failed to converge" in str(exc_info.value)

