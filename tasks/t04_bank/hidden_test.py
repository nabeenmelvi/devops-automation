import pytest
from bank import Account, InsufficientFundsError


def test_create_validation():
    assert Account("ann").balance == 0.0
    assert Account("ann", 10).balance == 10
    for args in (("",), ("  ",), ("ann", -1)):
        with pytest.raises(ValueError):
            Account(*args)


def test_deposit_withdraw():
    a = Account("ann", 100)
    a.deposit(50)
    a.withdraw(30)
    assert a.balance == 120
    for bad in (0, -5):
        with pytest.raises(ValueError):
            a.deposit(bad)
        with pytest.raises(ValueError):
            a.withdraw(bad)


def test_insufficient_funds_keeps_balance():
    a = Account("ann", 10)
    with pytest.raises(InsufficientFundsError):
        a.withdraw(11)
    assert a.balance == 10
    assert a.history == []


def test_transfer_ok_and_history():
    a, b = Account("a", 100), Account("b", 5)
    a.transfer(b, 40)
    assert a.balance == 60 and b.balance == 45
    assert a.history == [("transfer_out", 40)]
    assert b.history == [("transfer_in", 40)]


def test_transfer_atomic_and_same_account():
    a, b = Account("a", 10), Account("b", 0)
    with pytest.raises(InsufficientFundsError):
        a.transfer(b, 50)
    assert a.balance == 10 and b.balance == 0
    assert a.history == [] and b.history == []
    with pytest.raises(ValueError):
        a.transfer(a, 1)
    with pytest.raises(ValueError):
        a.transfer(b, 0)


def test_history_is_copy_and_balance_readonly():
    a = Account("a", 10)
    a.deposit(5)
    h = a.history
    h.append(("x", 1))
    assert a.history == [("deposit", 5)]
    with pytest.raises(AttributeError):
        a.balance = 999
