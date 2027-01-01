"""Pure text helpers; no external services or user data storage."""

import re


def normalize_persian(text: str) -> str:
    """Normalize common Arabic letter variants without altering Latin text."""
    text = text.translate(str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ـ": ""}))
    text = re.sub(r"[ \t]+", " ", text)
    return "\n".join(line.strip() for line in text.strip().splitlines())


def split_message(text: str, limit: int = 4000) -> list[str]:
    """Split using UTF-16 units so emoji also fit Telegram's message limit."""
    if limit < 2:
        raise ValueError("Message limit must be at least two UTF-16 units.")
    chunks, buffer, size = [], [], 0
    for char in text:
        width = 2 if ord(char) > 0xFFFF else 1
        if size + width > limit:
            chunks.append("".join(buffer))
            buffer, size = [], 0
        buffer.append(char)
        size += width
    if buffer:
        chunks.append("".join(buffer))
    return chunks
