Create a Python module `roman.py` with two functions:
- `to_roman(n: int) -> str` converts an integer from 1 to 3999 to a Roman numeral using standard subtractive notation (e.g. 4 -> "IV", 1994 -> "MCMXCIV"). Raise `ValueError` if `n` is outside 1..3999 or is not an int (booleans are not valid).
- `from_roman(s: str) -> int` converts a Roman numeral back to an integer. Accept upper-case only. Raise `ValueError` for any invalid or non-canonical numeral (e.g. "IIII", "VX", "IC", "", "abc"). A numeral is valid only if `to_roman(from_roman(s)) == s`.
