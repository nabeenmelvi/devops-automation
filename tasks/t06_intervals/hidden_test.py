import pytest
from intervals import merge_intervals, total_covered


def test_basic_merge():
    assert merge_intervals([(1, 3), (2, 6), (8, 10), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]


def test_touching_merges_gap_does_not():
    assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]
    assert merge_intervals([(1, 2), (3, 4)]) == [(1, 2), (3, 4)]


def test_unsorted_and_nested():
    assert merge_intervals([(5, 6), (1, 10), (2, 3)]) == [(1, 10)]
    assert merge_intervals([(8, 9), (1, 2), (4, 5)]) == [(1, 2), (4, 5), (8, 9)]


def test_empty_single_point():
    assert merge_intervals([]) == []
    assert merge_intervals([(4, 4)]) == [(4, 4)]


def test_input_not_modified():
    data = [(5, 6), (1, 2)]
    merge_intervals(data)
    assert data == [(5, 6), (1, 2)]


def test_invalid():
    with pytest.raises(ValueError):
        merge_intervals([(3, 1)])
    with pytest.raises(ValueError):
        merge_intervals([(1, 2), (9, 4)])


def test_total_covered():
    assert total_covered([(1, 3), (2, 6), (8, 10)]) == 7
    assert total_covered([]) == 0
    assert total_covered([(1, 3), (3, 5)]) == 4
