"""Timeout-bounded asynchronous translation and joke providers."""

import httpx
from googletrans import Translator


async def translate_text(text: str, target: str) -> str:
    async with Translator(timeout=httpx.Timeout(15.0), raise_exception=True) as translator:
        result = await translator.translate(text, dest=target)
        if not result.text:
            raise ValueError("Translation provider returned empty text.")
        return result.text


async def fetch_joke() -> str:
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            "https://icanhazdadjoke.com/",
            headers={"Accept": "application/json", "User-Agent": "Translator-Tel-Bot"},
        )
        response.raise_for_status()
        joke = response.json().get("joke")
        if not isinstance(joke, str) or not joke.strip():
            raise ValueError("Joke provider returned no joke.")
        return joke
