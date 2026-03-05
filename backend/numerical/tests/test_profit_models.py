import pytest
from numerical.profit_models import build_profit_function
from numerical.utils import EquationParseError
import math

def test_profit_models_valid_financial_scenario():
    """Test standard valid revenue and cost parsing."""
    # Profit = Revenue - Cost
    # = (150 * x) - (50 * x + 10000)
    # = 100 * x - 10000
    # Root (Break-Even) = 100
    
    f, df = build_profit_function("150*x", "50*x + 10000")
    
    # Check Profit function eval
    assert f(0.0) == -10000.0
    assert f(100.0) == 0.0
    assert f(200.0) == 10000.0
    
    # Check Marginal Profit (Derivative) eval
    # If P(x) = 100x - 10000, then P'(x) = 100
    assert df(0.0) == 100.0
    assert df(100.0) == 100.0
    assert df(999.0) == 100.0

def test_profit_models_complex_derivative():
    """Test standard valid equations producing complex derivatives."""
    # Revenue = 10 * x**2
    # Cost = 50 * x + 100
    # Profit = 10*x**2 - 50*x - 100
    # Marginal Profit = 20*x - 50
    
    f, df = build_profit_function("10*x**2", "50*x + 100")
    
    assert f(10.0) == (10*100) - (50*10) - 100 # 1000 - 500 - 100 = 400
    assert df(10.0) == 20*10 - 50 # 150

def test_profit_models_empty_strings():
    """Test rejection of empty strings."""
    with pytest.raises(EquationParseError) as exc_info:
        build_profit_function("", "100")
    assert "cannot be empty" in str(exc_info.value)

def test_profit_models_invalid_syntax():
    """Test rejection of badly formed math."""
    with pytest.raises(EquationParseError) as exc_info:
        build_profit_function("150 * x + +", "100")
    assert "Failed to parse" in str(exc_info.value)

def test_profit_models_invalid_variables():
    """Test rejection of multiple variables. Only 'x' is allowed."""
    with pytest.raises(EquationParseError) as exc_info:
        build_profit_function("150 * x * y", "100")
    assert "Invalid variable or function detected: 'y'" in str(exc_info.value)

def test_profit_models_injection_attempt():
    """Test rejection of non-mathematical injection attempts."""
    with pytest.raises(EquationParseError) as exc_info:
        # Using string methods or typical python builtins
        build_profit_function("__import__('os').system('ls')", "100")
    assert "Invalid variable or function detected" in str(exc_info.value)

def test_profit_models_math_functions():
    """Valid math functions should parse."""
    f, df = build_profit_function("sin(x)", "0")
    
    assert math.isclose(f(math.pi / 2), 1.0)
    # Derivative of sin(x) is cos(x)
    assert math.isclose(df(0.0), 1.0)

