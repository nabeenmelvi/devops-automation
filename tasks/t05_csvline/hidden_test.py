import pytest
from csvline import parse_csv_line


def test_simple():
    assert parse_csv_line("a,b,c") == ["a", "b", "c"]
    assert parse_csv_line("a, b ,c") == ["a", " b ", "c"]


def test_empty_and_trailing():
    assert parse_csv_line("") == [""]
    assert parse_csv_line("a,b,") == ["a", "b", ""]
    assert parse_csv_line(",") == ["", ""]


def test_quotes():
    assert parse_csv_line('"a,b",c') == ["a,b", "c"]
    assert parse_csv_line('x,"he said ""hi""",y') == ["x", 'he said "hi"', "y"]
    assert parse_csv_line('""') == [""]
    assert parse_csv_line('"",a') == ["", "a"]


def test_errors():
    with pytest.raises(ValueError):
        parse_csv_line('"abc')
    with pytest.raises(ValueError):
        parse_csv_line('"ab"c,d')
    with pytest.raises(ValueError):
        parse_csv_line('a,"b')
