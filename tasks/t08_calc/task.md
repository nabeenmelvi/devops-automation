Create a Python module `calc.py` with a function `evaluate(expr: str) -> float` that evaluates an arithmetic expression WITHOUT using `eval`, `exec`, `ast` or `compile`:
- supports numbers (integers and decimals), `+`, `-`, `*`, `/`, parentheses and unary minus/plus (e.g. `-3`, `2*-3`, `-(1+2)`)
- standard precedence: `*` and `/` before `+` and `-`; operators of equal precedence are left-associative (`8/4/2` = 1, `10-3-2` = 5)
- whitespace is ignored
- raise `ZeroDivisionError` on division by zero
- raise `ValueError` for any malformed input: empty string, unbalanced parentheses, two numbers in a row (`1 2`), a trailing operator (`3+`), unknown characters (`2^3`, `abc`)
