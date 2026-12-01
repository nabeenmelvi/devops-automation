import pytest
from roman import to_roman, from_roman


def test_known_values():
    assert to_roman(1) == "I"
    assert to_roman(4) == "IV"
    assert to_roman(9) == "IX"
    assert to_roman(58) == "LVIII"
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(3999) == "MMMCMXCIX"


def test_to_roman_invalid():
    for bad in (0, -5, 4000):
        with pytest.raises(ValueError):
            to_roman(bad)
    with pytest.raises(ValueError):
        to_roman(True)
    with pytest.raises(ValueError):
        to_roman(3.5)


def test_from_roman_valid():
    assert from_roman("XLII") == 42
    assert from_roman("MCMXCIV") == 1994
    assert from_roman("MMMCMXCIX") == 3999


def test_from_roman_invalid():
    for bad in ("IIII", "VX", "IC", "", "abc", "iv", "IIV", "XM"):
        with pytest.raises(ValueError):
            from_roman(bad)


def test_round_trip():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n
