import pytest

SQ_BASIC_TOKENIZATION_TESTS = [
    (
        "Askush nuk mund t’i nënshtrohet torturës ose dënimeve ose "
        "trajtimeve çnjerëzore ose poshtëruese.",
        [
            "Askush",
            "nuk",
            "mund",
            "t’i",
            "nënshtrohet",
            "torturës",
            "ose",
            "dënimeve",
            "ose",
            "trajtimeve",
            "çnjerëzore",
            "ose",
            "poshtëruese",
            ".",
        ],
    ),
]


@pytest.mark.parametrize("text,expected_tokens", SQ_BASIC_TOKENIZATION_TESTS)
def test_sq_tokenizer_basic(sq_tokenizer, text, expected_tokens):
    tokens = sq_tokenizer(text)
    token_list = [token.text for token in tokens if not token.is_space]
    assert expected_tokens == token_list


@pytest.mark.parametrize(
    "text", ["p.sh.", "P.sh.", "etj.", "Znj.", "Prof.", "sh.p.k.", "p.e.s."]
)
def test_sq_tokenizer_abbreviations(sq_tokenizer, text):
    tokens = sq_tokenizer(text)
    assert len(tokens) == 1
    assert tokens[0].text == text


def test_sq_tokenizer_abbreviations_in_sentence(sq_tokenizer):
    text = "Znj. Hoxha punon në Agro sh.p.k., p.sh. si inxhiniere."
    tokens = [t.text for t in sq_tokenizer(text)]
    assert tokens == [
        "Znj.",
        "Hoxha",
        "punon",
        "në",
        "Agro",
        "sh.p.k.",
        ",",
        "p.sh.",
        "si",
        "inxhiniere",
        ".",
    ]


def test_sq_tokenizer_abbreviation_norm(sq_tokenizer):
    tokens = sq_tokenizer("etj.")
    assert tokens[0].norm_ == "e të tjera"
