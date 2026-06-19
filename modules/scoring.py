from difflib import SequenceMatcher
import unicodedata


def normalize_text(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value or "")
    without_marks = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return "".join(without_marks.split()).lower()


def similarity_score(expected: str, actual: str) -> int:
    clean_expected = normalize_text(expected)
    clean_actual = normalize_text(actual)
    if not clean_expected:
        return 0
    return int(SequenceMatcher(None, clean_expected, clean_actual).ratio() * 100)
