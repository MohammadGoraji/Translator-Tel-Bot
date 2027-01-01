"""Telegram commands and per-user conversation state."""

import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from .config import LANGUAGES, Settings
from .services import fetch_joke, translate_text
from .text import normalize_persian, split_message

LOGGER = logging.getLogger(__name__)


async def reply(update: Update, text: str) -> None:
    if update.effective_message:
        for chunk in split_message(text):
            await update.effective_message.reply_text(chunk)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await reply(
        update,
        "👋 Welcome to Translator Bot!\n\n"
        "/translate — choose a language, then send your text\n"
        "/fixpersian <text> — normalize Persian letters and spacing\n"
        "/joke — get a dad joke\n"
        "/stop — cancel the current mode\n"
        "/help — show this guide\n\n"
        "Available: English · فارسی · Deutsch · Español · Français\n\n"
        "Privacy: translation text is sent to Google's translation service. "
        "Don't send passwords or confidential information. "
        "Messages are not automatically forwarded or stored by this bot. "
        "Your selected mode resets when the bot restarts.",
    )


async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings: Settings = context.bot_data["settings"]
    context.user_data["mode"] = "translate"
    context.user_data.setdefault("language", settings.default_language)
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"lang:{code}")]
        for code, name in LANGUAGES.items()
    ]
    await update.effective_message.reply_text(
        "Choose your target language:", reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def choose_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if not query:
        return
    if not update.effective_chat or update.effective_chat.type != ChatType.PRIVATE:
        await query.answer("Please use the bot in a private chat.", show_alert=True)
        return
    target = (query.data or "").removeprefix("lang:")
    if target not in LANGUAGES:
        await query.answer("Unsupported language.", show_alert=True)
        return
    await query.answer()
    context.user_data.update(mode="translate", language=target)
    await query.edit_message_text(
        f"✅ Translating into {LANGUAGES[target]}. Send text, or /stop to finish."
    )


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data.pop("mode", None)
    await reply(update, "✅ Mode cleared. Use /translate or /fixpersian to start again.")


async def fix_persian(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = " ".join(context.args).strip()
    if text:
        await reply(update, normalize_persian(text))
    else:
        context.user_data["mode"] = "fixpersian"
        await reply(
            update, "Send Persian text to normalize its letters and spacing. /stop cancels."
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.effective_message.text or ""
    mode = context.user_data.get("mode")
    if mode == "fixpersian":
        await reply(update, normalize_persian(text) or "Please send some text.")
        return
    if mode != "translate":
        await reply(
            update, "Use /translate to choose a language, or /fixpersian to normalize text."
        )
        return
    if not text.strip():
        await reply(update, "Please send some text.")
        return
    try:
        translated = await translate_text(text, context.user_data["language"])
    except Exception as error:
        LOGGER.warning("Translation failed (%s)", type(error).__name__)
        await reply(update, "❌ Translation is unavailable right now. Please try again later.")
        return
    await reply(update, translated)


async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        text = await fetch_joke()
    except Exception as error:
        LOGGER.warning("Joke service failed (%s)", type(error).__name__)
        await reply(update, "❌ Couldn't fetch a joke right now. Please try again later.")
        return
    await reply(update, text)


async def share(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Only the owner can explicitly publish their own command text."""
    settings: Settings = context.bot_data["settings"]
    if not settings.channel_id or not settings.admin_id:
        await reply(update, "Channel publishing is not configured.")
        return
    if update.effective_user.id != settings.admin_id:
        await reply(update, "Channel publishing is available only to the bot owner.")
        return
    text = " ".join(context.args).strip()
    if not text:
        await reply(update, "Usage: /share <text> — publish this text to the configured channel.")
        return
    for chunk in split_message(text):
        await context.bot.send_message(chat_id=settings.channel_id, text=chunk)
    await reply(update, "✅ Published to the configured channel.")


async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await reply(update, "Unknown command. Use /help for available commands.")


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Never dump Update objects, exception messages, private text, or request URLs.
    LOGGER.error("Update failed (%s)", type(context.error).__name__)
