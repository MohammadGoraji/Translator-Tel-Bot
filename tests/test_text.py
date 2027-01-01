import pytest

from translator_bot.text import normalize_persian, split_message


def test_persian_normalization_preserves_english_and_newlines():
    assert normalize_persian("  كتاب  براي\nPython\t test  ") == "کتاب برای\nPython test"


def test_existing_persian_text_and_half_spaces_are_preserved():
    assert normalize_persian("می‌روم ۱۲۳") == "می‌روم ۱۲۳"


@pytest.mark.parametrize("text", ["hello", "الف" * 9000, "😀" * 5000, "a😀ب" * 2000])
def test_long_responses_fit_telegram_and_reconstruct_original(text):
    chunks = split_message(text)
    assert "".join(chunks) == text
    assert all(len(part.encode("utf-16-le")) // 2 <= 4000 for part in chunks)


def test_empty_text_has_no_messages():
    assert split_message("") == []
