import pytest
import math
from numerical.fixed_point import fixed_point
from numerical.utils import ConvergenceError

def test_fixed_point_basic_root():
    """Test convergence on x^2 - x - 2 = 0 using g(x) = sqrt(x + 2)"""
    # Root is at x=2
    def g(x):
        return math.sqrt(x + 2.0)
        
    root, log = fixed_point(g, 1.5, tol=1e-5)
    
    assert isinstance(root, float)
    assert abs(root - 2.0) < 1e-4
    
    # Check log structure
    last_step = log[-1]
    assert "step" in last_step
    assert "x" in last_step
    assert "fx" in last_step
    assert "error" in last_step
    assert last_step["error"] < 1e-5

def test_fixed_point_exact_root():
    """Test when the initial guess is exactly the root."""
    def g(x):
        return math.sqrt(x + 2.0)
        
    root, log = fixed_point(g, 2.0) 
    
    assert root == 2.0
    assert len(log) == 1
    assert log[0]["fx"] == 0.0
    assert log[0]["error"] == 0.0

def test_fixed_point_rapid_divergence():
    """Test exception when method diverges bounds explosively."""
    # Solving x^2 - x - 2 = 0 using g(x) = x^2 - 2 (this diverges out of control quickly for |x| > 2)
    def g(x):
        return x**2 - 2.0
        
    with pytest.raises(ConvergenceError) as exc_info:
        # Starting slightly off root 2
        fixed_point(g, 3.0)
        
    assert "diverged rapidly" in str(exc_info.value)

def test_fixed_point_convergence_error():
    """Test exception when max_iter is exhausted via slow movement."""
    # A function that moves very slowly
    def g(x):
        return x + 1e-3
        
    with pytest.raises(ConvergenceError) as exc_info:
        fixed_point(g, 0.0, tol=1e-15, max_iter=5)
        
    assert "failed to converge" in str(exc_info.value)
