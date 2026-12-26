import pytest


@pytest.mark.issue(14112)
@pytest.mark.parametrize(
    "text,expected",
    [
        ("۲۰۰۰.۱", ["۲۰۰۰.۱"]),
        ("۲۰۰۰.۱ ریال", ["۲۰۰۰.۱", "ریال"]),
        ("۲۰۰۰.۱﷼", ["۲۰۰۰.۱", "﷼"]),
        ("2000.1﷼", ["2000.1", "﷼"]),
        ("۲۰۰۰﷼", ["۲۰۰۰", "﷼"]),
        ("۲۰%", ["۲۰", "%"]),
        ("۲۰٪", ["۲۰", "٪"]),
        ("20%", ["20", "%"]),
        ("۲kg", ["۲", "kg"]),
        ("۱۸+", ["۱۸", "+"]),
    ],
)
def test_fa_numeric_tokenization(fa_tokenizer, text, expected):
    assert [token.text for token in fa_tokenizer(text)] == expected
