Create a Python module `csvline.py` with a function `parse_csv_line(line: str) -> list[str]` that parses ONE line of CSV text WITHOUT using the `csv` module:
- fields are separated by commas
- a field may be wrapped in double quotes; inside quotes, commas are literal and a doubled quote `""` means one literal quote character
- unquoted fields are kept as-is (do not strip spaces)
- an empty line returns `[""]`; trailing commas produce trailing empty fields (e.g. `"a,b,"` -> `["a", "b", ""]`)
- raise `ValueError` if a quoted field is never closed, or if there are characters after a closing quote before the next comma (e.g. `"ab"c,d`)
