import pytest
from lru import LRUCache


def test_capacity_validation():
    for bad in (0, -1, 1.5, "3"):
        with pytest.raises(ValueError):
            LRUCache(bad)


def test_basic_eviction():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.put("c", 3)
    assert "a" not in c
    assert c.get("a") is None
    assert c.get("b") == 2 and c.get("c") == 3
    assert len(c) == 2


def test_get_refreshes_recency():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2)
    assert c.get("a") == 1
    c.put("c", 3)
    assert "b" not in c and "a" in c


def test_update_refreshes_and_no_growth():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.put("a", 10)
    assert len(c) == 2
    c.put("c", 3)
    assert "b" not in c
    assert c.get("a") == 10


def test_contains_does_not_refresh():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2)
    assert "a" in c
    c.put("c", 3)
    assert "a" not in c


def test_keys_order():
    c = LRUCache(3)
    c.put("a", 1); c.put("b", 2); c.put("c", 3)
    c.get("a")
    assert c.keys() == ["b", "c", "a"]
