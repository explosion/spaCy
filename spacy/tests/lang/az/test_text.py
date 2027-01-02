import pytest

from spacy.lang.az.lex_attrs import like_num


@pytest.mark.parametrize(
    "word",
    [
        "sıfır",
        "bir",
        "altı",
        "yeddi",
        "milyon",
        "100",
        "birinci",
        "yeddinci",
        "doqquzuncu",
        "100üncü",
        "1-ci",
        "6-cı",
        "10-cu",
        "3-cü",
        "2026-cı",
        "5-inci",
    ],
)
def test_az_lex_attrs_like_number_cardinal_ordinal(word):
    assert like_num(word)


def _az_upper(text):
    # str.upper() maps i -> I; Azerbaijani needs i -> İ and ı -> I
    return text.replace("i", "İ").replace("ı", "I").upper()


@pytest.mark.parametrize("word", ["iki", "altı", "yeddinci", "üçüncü", "milyon"])
def test_az_lex_attrs_capitals(word):
    assert like_num(_az_upper(word))
    assert like_num(_az_upper(word[0]) + word[1:])


@pytest.mark.parametrize("word", ["yedinci", "kitab", "5-ə", "on-bir", "ci"])
def test_az_lex_attrs_not_like_number(word):
    assert not like_num(word)


def test_az_tokenizer_keeps_digit_ordinals(az_tokenizer):
    doc = az_tokenizer("2026-cı ilin 6-cı ayı")
    assert [t.text for t in doc] == ["2026-cı", "ilin", "6-cı", "ayı"]
    assert [t.like_num for t in doc] == [True, False, True, False]
