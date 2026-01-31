import re

from hexo_fm.io.files import search_text


def test_literal_search_case_insensitive():
    text = "Hello World"
    assert search_text(text, "hello", regex=False, case_sensitive=False)
    assert not search_text(text, "hello", regex=False, case_sensitive=True)


def test_regex_search_case():
    text = "Tag: Hello"
    assert search_text(text, r"tag:\s+hello", regex=True, case_sensitive=False)
    assert not search_text(text, r"tag:\s+hello", regex=True, case_sensitive=True)


def test_regex_invalid_raises():
    text = "abc"
    try:
        search_text(text, r"(abc", regex=True, case_sensitive=False)
    except re.error:
        assert True
    else:
        assert False
