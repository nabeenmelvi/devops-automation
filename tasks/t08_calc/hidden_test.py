import pytest
from calc import evaluate


def test_precedence_and_assoc():
    assert evaluate("2+3*4") == 14
    assert evaluate("(2+3)*4") == 20
    assert evaluate("8/4/2") == 1
    assert evaluate("10-3-2") == 5


def test_unary():
    assert evaluate("-3") == -3
    assert evaluate("2*-3") == -6
    assert evaluate("-(1+2)") == -3
    assert evaluate("+4") == 4
    assert evaluate("--2") == 2


def test_decimals_and_spaces():
    assert abs(evaluate(" 1.5 + 2.25 ") - 3.75) < 1e-9
    assert abs(evaluate("0.1*3") - 0.3) < 1e-9


def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("1/0")
    with pytest.raises(ZeroDivisionError):
        evaluate("5/(2-2)")


def test_malformed():
    for bad in ("", "   ", "(1+2", "1+2)", "1 2", "3+", "*3", "2^3", "abc", "()", "1..2"):
        with pytest.raises(ValueError):
            evaluate(bad)
