"""Environment configuration, validated before opening network connections."""

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass

LANGUAGES = {
    "en": "English",
    "fa": "فارسی",
    "de": "Deutsch",
    "es": "Español",
    "fr": "Français",
}


@dataclass(frozen=True, repr=False)
class Settings:
    bot_token: str
    default_language: str = "en"
    channel_id: int | None = None
    admin_id: int | None = None

    def __repr__(self) -> str:
        return "Settings(bot_token=<redacted>)"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        env = os.environ if env is None else env
        token = env.get("BOT_TOKEN", "").strip()
        if not re.fullmatch(r"\d{6,12}:[A-Za-z0-9_-]{30,}", token):
            raise ValueError("Set BOT_TOKEN to a valid token from @BotFather.")
        language = env.get("DEFAULT_LANGUAGE", "en").strip().lower()
        if language not in LANGUAGES:
            raise ValueError("DEFAULT_LANGUAGE must be en, fa, de, es, or fr.")

        def optional_id(name: str) -> int | None:
            value = env.get(name, "").strip()
            if not value:
                return None
            try:
                result = int(value)
            except ValueError:
                raise ValueError(f"{name} must be a numeric Telegram ID.") from None
            if result == 0 or (name == "ADMIN_ID" and result < 0):
                raise ValueError(f"{name} must be a nonzero, valid Telegram ID.")
            return result

        channel_id, admin_id = optional_id("CHANNEL_ID"), optional_id("ADMIN_ID")
        if (channel_id is None) != (admin_id is None):
            raise ValueError("Set both CHANNEL_ID and ADMIN_ID, or leave both empty.")
        return cls(token, language, channel_id, admin_id)
