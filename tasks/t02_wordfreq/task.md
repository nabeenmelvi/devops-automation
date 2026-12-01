Create a Python module `wordfreq.py` with a function `top_words(text: str, n: int) -> list[tuple[str, int]]` that:
- splits the text into words, ignoring case and punctuation (e.g. "Hello," and "hello" are the same word)
- returns the `n` most frequent words as `(word, count)` tuples, most frequent first
- breaks ties alphabetically (a before b)
- returns an empty list if `n <= 0` or the text has no words
