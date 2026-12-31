import pytest


@pytest.mark.parametrize(
    "word", ["është", "për", "në", "që", "të", "një", "këtë", "janë", "çdo"]
)
def test_sq_stop_words_with_diacritics(sq_tokenizer, word):
    tok = sq_tokenizer(word)[0]
    assert tok.is_stop


@pytest.mark.parametrize("word", ["eshte", "per", "nje", "kete"])
def test_sq_stop_words_without_diacritics(sq_tokenizer, word):
    tok = sq_tokenizer(word)[0]
    assert tok.is_stop


@pytest.mark.parametrize("word", ["Kuvendi", "qeveria", "ligji"])
def test_sq_not_stop_words(sq_tokenizer, word):
    tok = sq_tokenizer(word)[0]
    assert not tok.is_stop
