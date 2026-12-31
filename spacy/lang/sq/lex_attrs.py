from ...attrs import LIKE_NUM

_num_words = [
    "zero",
    "një",
    "dy",
    "tre",
    "tri",
    "katër",
    "pesë",
    "gjashtë",
    "shtatë",
    "tetë",
    "nëntë",
    "dhjetë",
    "njëmbëdhjetë",
    "dymbëdhjetë",
    "trembëdhjetë",
    "katërmbëdhjetë",
    "pesëmbëdhjetë",
    "gjashtëmbëdhjetë",
    "shtatëmbëdhjetë",
    "tetëmbëdhjetë",
    "nëntëmbëdhjetë",
    "njëzet",
    "tridhjetë",
    "dyzet",
    "katërdhjetë",
    "pesëdhjetë",
    "gjashtëdhjetë",
    "shtatëdhjetë",
    "tetëdhjetë",
    "nëntëdhjetë",
    "qind",
    "njëqind",
    "dyqind",
    "treqind",
    "katërqind",
    "pesëqind",
    "gjashtëqind",
    "shtatëqind",
    "tetëqind",
    "nëntëqind",
    "mijë",
    "milion",
    "milionë",
    "miliard",
    "miliardë",
    "bilion",
    "bilionë",
]

_ordinal_words = [
    "dytë",
    "tretë",
    "katërt",
    "pestë",
    "njëzetë",
    "qindtë",
    "mijtë",
]

# Albanian is often typed without diacritics ("nje", "dhjete"), so words are
# also matched with ë and ç folded to e and c.
_fold = str.maketrans("ëç", "ec")
_words = set(_num_words + _ordinal_words)
_words |= {w.translate(_fold) for w in _words}


def like_num(text):
    if text.startswith(("+", "-", "±", "~")):
        text = text[1:]
    text = text.replace(",", "").replace(".", "")
    if text.isdigit():
        return True
    if text.count("/") == 1:
        num, denom = text.split("/")
        if num.isdigit() and denom.isdigit():
            return True
    return text.lower() in _words


LEX_ATTRS = {LIKE_NUM: like_num}
