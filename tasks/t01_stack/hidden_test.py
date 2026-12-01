import pytest
from stack import Stack


def test_push_pop_order():
    s = Stack()
    s.push(1); s.push(2); s.push(3)
    assert s.pop() == 3 and s.pop() == 2 and s.pop() == 1


def test_peek_does_not_remove():
    s = Stack()
    s.push("a")
    assert s.peek() == "a"
    assert s.size() == 1


def test_empty_behaviour():
    s = Stack()
    assert s.is_empty() is True
    assert s.size() == 0 and len(s) == 0
    with pytest.raises(IndexError):
        s.pop()
    with pytest.raises(IndexError):
        s.peek()


def test_len_matches_size():
    s = Stack()
    for i in range(5):
        s.push(i)
    assert len(s) == s.size() == 5
