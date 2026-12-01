Create a Python module `intervals.py` with a function `merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]` that:
- merges all overlapping OR touching intervals (e.g. (1,3) and (3,5) merge into (1,5); (1,2) and (3,4) do NOT merge because they do not touch)
- returns the result sorted by start, as a list of tuples
- does not modify the input list
- raises `ValueError` if any interval has start > end (start == end is allowed)
- returns an empty list for empty input
Also add `total_covered(intervals) -> int` returning the total length covered by the union of the intervals (sum of end - start of the merged intervals).
