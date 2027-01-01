import pytest

from spacy.lang.tr.lex_attrs import like_num


def test_tr_tokenizer_handles_long_text(tr_tokenizer):
    text = """Pamuk nasıl ipliğe dönüştürülür?

Sıkıştırılmış balyalar halindeki pamuk, iplik fabrikasına getirildiğinde hem
lifleri birbirine dolaşmıştır, hem de tarladan toplanırken araya bitkinin
parçaları karışmıştır. Üstelik balyalardaki pamuğun cinsi aynı olsa bile kalitesi
değişeceğinden, önce bütün balyaların birbirine karıştırılarak harmanlanması gerekir.

Daha sonra pamuk yığınları, liflerin açılıp temizlenmesi için tek bir birim halinde
birleştirilmiş çeşitli makinelerden geçirilir.Bunlardan biri, dönen tokmaklarıyla
pamuğu dövüp kabartarak dağınık yumaklar haline getiren ve liflerin arasındaki yabancı
maddeleri temizleyen hallaç makinesidir. Daha sonra tarak makinesine giren pamuk demetleri,
herbirinin yüzeyinde yüzbinlerce incecik iğne bulunan döner silindirlerin arasından geçerek lif lif ayrılır
ve tül inceliğinde gevşek bir örtüye dönüşür. Ama bir sonraki makine bu lifleri dağınık
ve gevşek bir biçimde birbirine yaklaştırarak 2 cm eninde bir pamuk şeridi haline getirir."""
    tokens = tr_tokenizer(text)
    assert len(tokens) == 146


@pytest.mark.parametrize(
    "word",
    [
        "bir",
        "iki",
        "dört",
        "altı",
        "milyon",
        "100",
        "birinci",
        "üçüncü",
        "beşinci",
        "100üncü",
        "8inci",
    ],
)
def test_tr_lex_attrs_like_number_cardinal_ordinal(word):
    assert like_num(word)


@pytest.mark.parametrize(
    ("word", "upper"),
    [
        ("beş", "BEŞ"),
        ("yedi", "YEDİ"),
        ("yedinci", "YEDİNCİ"),
        ("birinci", "BİRİNCİ"),
        ("milyonuncu", "MİLYONUNCU"),
    ],
)
def test_tr_lex_attrs_capitals(word, upper):
    assert like_num(word)
    assert like_num(upper)


@pytest.mark.parametrize(
    "word",
    [
        "BİR",
        "İKİ",
        "İki",
        "ALTI",
        "YEDİ",
        "SEKİZ",
        "KIRK",
        "ALTMIŞ",
        "BİN",
        "MİLYON",
        "MİLYAR",
        "BİRİNCİ",
        "İKİNCİ",
        "ALTINCI",
        "KIRKINCI",
        "ALTMIŞINCI",
        "MİLYONUNCU",
        "1'inci",
        "2'nci",
        "5'inci",
        "100'üncü",
        "1'İNCİ",
        "100’ÜNCÜ",
    ],
)
def test_tr_lex_attrs_turkish_uppercase_and_apostrophe_ordinals(word):
    assert like_num(word)


@pytest.mark.parametrize("word", ["inci", "'inci", "abc'inci", "İSTANBUL"])
def test_tr_lex_attrs_non_numbers(word):
    assert not like_num(word)
