from wordfreq import top_words


def test_basic_counts():
    assert top_words("the cat and the hat and the bat", 2) == [("the", 3), ("and", 2)]


def test_case_and_punctuation():
    assert top_words("Hello, hello! HELLO? world.", 1) == [("hello", 3)]


def test_tie_break_alphabetical():
    assert top_words("b a c", 3) == [("a", 1), ("b", 1), ("c", 1)]


def test_edge_cases():
    assert top_words("", 3) == []
    assert top_words("word", 0) == []
    assert top_words("word", -1) == []
    assert top_words("a a b", 10) == [("a", 2), ("b", 1)]
