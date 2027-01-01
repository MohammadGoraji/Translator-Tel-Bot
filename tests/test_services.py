from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
import pytest

from translator_bot import services


async def test_translation_uses_async_provider_and_target(monkeypatch):
    provider = SimpleNamespace(translate=AsyncMock(return_value=SimpleNamespace(text="سلام")))
    manager = AsyncMock()
    manager.__aenter__.return_value = provider
    monkeypatch.setattr(services, "Translator", lambda **kwargs: manager)
    assert await services.translate_text("hello", "fa") == "سلام"
    provider.translate.assert_awaited_once_with("hello", dest="fa")
    manager.__aexit__.assert_awaited_once()


@pytest.mark.parametrize("status,payload", [(200, {"joke": "A dad joke."}), (503, {}), (200, {})])
async def test_joke_provider_handles_http_and_malformed_data(monkeypatch, status, payload):
    original_client = httpx.AsyncClient
    transport = httpx.MockTransport(lambda request: httpx.Response(status, json=payload))
    monkeypatch.setattr(
        services.httpx,
        "AsyncClient",
        lambda **kwargs: original_client(transport=transport, **kwargs),
    )
    if status == 200 and payload:
        assert await services.fetch_joke() == "A dad joke."
    else:
        with pytest.raises((httpx.HTTPStatusError, ValueError)):
            await services.fetch_joke()
