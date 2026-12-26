import pytest


@pytest.mark.parametrize("text", ["ق.م", "إلخ", "ص.ب", "ت."])
def test_ar_tokenizer_handles_abbr(ar_tokenizer, text):
    tokens = ar_tokenizer(text)
    assert len(tokens) == 1


def test_ar_tokenizer_handles_exc_in_text(ar_tokenizer):
    text = "تعود الكتابة الهيروغليفية إلى سنة 3200 ق.م"
    tokens = ar_tokenizer(text)
    assert len(tokens) == 7
    assert tokens[6].text == "ق.م"


def test_ar_tokenizer_handles_exc_in_text_2(ar_tokenizer):
    text = "يبلغ طول مضيق طارق 14كم "
    tokens = ar_tokenizer(text)
    assert len(tokens) == 6


@pytest.mark.parametrize("text", ["أنا", "نا", "ثنى"])
def test_ar_tokenizer_keeps_norm_of_common_words(ar_tokenizer, text):
    # "أنا" is the pronoun "I" and "ثنى" a verb: they must not be normalized
    # as hadith transmission abbreviations ("أنبأنا", "حدثني").
    tokens = ar_tokenizer(text)
    assert len(tokens) == 1
    assert tokens[0].norm_ == text


def test_ar_tokenizer_norm_of_pronoun_in_text(ar_tokenizer):
    tokens = ar_tokenizer("أنا طالب")
    assert [t.norm_ for t in tokens] == ["أنا", "طالب"]
