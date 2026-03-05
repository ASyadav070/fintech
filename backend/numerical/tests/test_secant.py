import pytest
from numerical.secant import secant
from numerical.utils import ConvergenceError

def test_secant_basic_root():
    """Test convergence on a simple polynomial: x^2 - 4 = 0"""
    def f(x):
        return x**2 - 4.0
        
    root, log = secant(f, 3.0, 2.5, tol=1e-5)
    
    assert isinstance(root, float)
    assert abs(root - 2.0) < 1e-4
    
    # Check log structure
    last_step = log[-1]
    assert "step" in last_step
    assert "x" in last_step
    assert "fx" in last_step
    assert "error" in last_step
    assert abs(last_step["fx"]) < 1e-5

def test_secant_exact_root():
    """Test when the second guess is exactly the root."""
    def f(x):
        return x - 3.0
        
    root, log = secant(f, 0.0, 3.0) 
    
    assert root == 3.0
    assert len(log) == 1
    assert log[0]["fx"] == 0.0

def test_secant_division_by_zero():
    """Test exception when f(x1) == f(x0) causing horizontal secant."""
    def f(x):
        return x**2 - 4.0
        
    with pytest.raises(ConvergenceError) as exc_info:
        # f(-1) = -3 and f(1) = -3, so f(x1) - f(x0) = 0
        secant(f, -1.0, 1.0)
        
    assert "Horizontal secant line detected" in str(exc_info.value)

def test_secant_convergence_error():
    """Test exception when max_iter is exhausted."""
    def f(x):
        return x**2 - 2.0
        
    with pytest.raises(ConvergenceError) as exc_info:
        # Impossibly tight tolerance with very few iterations allowed
        secant(f, 0.0, 1.0, tol=1e-15, max_iter=2)
        
    assert "failed to converge" in str(exc_info.value)
