from ...symbols import NORM, ORTH
from ...util import update_exc
from ..tokenizer_exceptions import BASE_EXCEPTIONS

_exc = {}

for orth, norm in [
    ("p.sh.", "për shembull"),
    ("etj.", "e të tjera"),
    ("nr.", "numër"),
    ("z.", "zoti"),
    ("znj.", "zonja"),
    ("zj.", "zonjusha"),
    ("prof.", "profesor"),
    ("dr.", "doktor"),
    ("ing.", "inxhinier"),
    ("av.", "avokat"),
    ("rr.", "rruga"),
    ("bul.", "bulevardi"),
    ("sh.a.", "shoqëri aksionare"),
    ("sh.p.k.", "shoqëri me përgjegjësi të kufizuar"),
    ("fq.", "faqe"),
    ("kap.", "kapitulli"),
    ("shek.", "shekulli"),
    ("p.e.s.", "para erës sonë"),
    ("e.s.", "erës sonë"),
    ("p.K.", "para Krishtit"),
    ("mln.", "milion"),
    ("mld.", "miliard"),
    ("tel.", "telefon"),
    ("dt.", "datë"),
]:
    _exc[orth] = [{ORTH: orth, NORM: norm}]
    capitalized = orth[0].upper() + orth[1:]
    if capitalized != orth:
        _exc[capitalized] = [{ORTH: capitalized, NORM: norm}]


TOKENIZER_EXCEPTIONS = update_exc(BASE_EXCEPTIONS, _exc)
