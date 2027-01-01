from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from translator_bot import handlers
from translator_bot.config import Settings


@pytest.fixture
def chat():
    message = SimpleNamespace(text="سلام", reply_text=AsyncMock())
    update = SimpleNamespace(
        effective_message=message,
        effective_user=SimpleNamespace(id=42),
        effective_chat=SimpleNamespace(type="private"),
    )
    context = SimpleNamespace(
        user_data={},
        args=[],
        bot=SimpleNamespace(send_message=AsyncMock()),
        bot_data={"settings": Settings("123456789:" + "x" * 35)},
    )
    return update, context


async def test_translation_is_delivered_to_original_chat(chat, monkeypatch):
    update, context = chat
    provider = AsyncMock(return_value="Hello")
    monkeypatch.setattr(handlers, "translate_text", provider)
    context.user_data.update(mode="translate", language="en")
    await handlers.handle_text(update, context)
    provider.assert_awaited_once_with("سلام", "en")
    update.effective_message.reply_text.assert_awaited_once_with("Hello")
    context.bot.send_message.assert_not_awaited()


async def test_provider_failure_is_recoverable_and_private(chat, monkeypatch, caplog):
    update, context = chat
    secret = "private user text and credential"
    monkeypatch.setattr(handlers, "translate_text", AsyncMock(side_effect=RuntimeError(secret)))
    context.user_data.update(mode="translate", language="en")
    await handlers.handle_text(update, context)
    assert "unavailable" in update.effective_message.reply_text.call_args.args[0]
    assert secret not in caplog.text
    assert context.user_data["mode"] == "translate"


async def test_fixpersian_uses_arguments_instead_of_command(chat):
    update, context = chat
    update.effective_message.text = "/fixpersian كتاب"
    context.args = ["كتاب"]
    await handlers.fix_persian(update, context)
    update.effective_message.reply_text.assert_awaited_once_with("کتاب")


async def test_fixpersian_waits_for_text_then_stop_cancels(chat):
    update, context = chat
    await handlers.fix_persian(update, context)
    assert context.user_data["mode"] == "fixpersian"
    update.effective_message.text = "كتاب"
    await handlers.handle_text(update, context)
    assert update.effective_message.reply_text.call_args.args == ("کتاب",)
    await handlers.stop(update, context)
    assert "mode" not in context.user_data


async def test_idle_message_never_translates_or_forwards(chat, monkeypatch):
    update, context = chat
    provider = AsyncMock()
    monkeypatch.setattr(handlers, "translate_text", provider)
    await handlers.handle_text(update, context)
    provider.assert_not_awaited()
    context.bot.send_message.assert_not_awaited()


async def test_language_selection_is_scoped_to_user(chat):
    update, context = chat
    update.callback_query = SimpleNamespace(
        data="lang:fa", answer=AsyncMock(), edit_message_text=AsyncMock()
    )
    await handlers.choose_language(update, context)
    assert context.user_data == {"mode": "translate", "language": "fa"}
    first_user_state = context.user_data.copy()
    other_user = SimpleNamespace(user_data={})
    update.callback_query.data = "lang:de"
    await handlers.choose_language(update, other_user)
    assert other_user.user_data == {"mode": "translate", "language": "de"}
    assert context.user_data == first_user_state


async def test_unsupported_callback_cannot_change_language(chat):
    update, context = chat
    update.callback_query = SimpleNamespace(
        data="lang:invalid", answer=AsyncMock(), edit_message_text=AsyncMock()
    )
    await handlers.choose_language(update, context)
    assert context.user_data == {}
    update.callback_query.edit_message_text.assert_not_awaited()


async def test_share_is_owner_only_and_requires_explicit_text(chat):
    update, context = chat
    context.bot_data["settings"] = Settings("unused", channel_id=-10042, admin_id=100)
    context.args = ["private", "message"]
    await handlers.share(update, context)
    context.bot.send_message.assert_not_awaited()
    update.effective_user.id = 100
    context.args = []
    await handlers.share(update, context)
    context.bot.send_message.assert_not_awaited()
    context.args = ["Publish", "this"]
    await handlers.share(update, context)
    context.bot.send_message.assert_awaited_once_with(chat_id=-10042, text="Publish this")


async def test_joke_failure_does_not_leak_exception(chat, monkeypatch, caplog):
    update, context = chat
    monkeypatch.setattr(handlers, "fetch_joke", AsyncMock(side_effect=ValueError("private URL")))
    await handlers.joke(update, context)
    assert "private URL" not in caplog.text
    assert "Couldn't fetch" in update.effective_message.reply_text.call_args.args[0]
