"""Application assembly and a side-effect-free import path."""

import logging

from dotenv import load_dotenv
from telegram import BotCommand, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from . import handlers
from .config import Settings


async def post_init(application: Application) -> None:
    await application.bot.set_my_commands(
        [
            BotCommand("start", "Welcome and privacy information"),
            BotCommand("translate", "Choose a target language"),
            BotCommand("fixpersian", "Normalize Persian letters and spacing"),
            BotCommand("joke", "Get a dad joke"),
            BotCommand("stop", "Cancel the current mode"),
            BotCommand("help", "Show available commands"),
        ]
    )


def create_application(settings: Settings) -> Application:
    application = Application.builder().token(settings.bot_token).post_init(post_init).build()
    application.bot_data["settings"] = settings
    private = filters.ChatType.PRIVATE
    commands = {
        "start": handlers.start,
        "help": handlers.start,
        "translate": handlers.translate,
        "stop": handlers.stop,
        "fixpersian": handlers.fix_persian,
        "joke": handlers.joke,
        "share": handlers.share,
    }
    for name, handler in commands.items():
        application.add_handler(CommandHandler(name, handler, filters=private))
    application.add_handler(CallbackQueryHandler(handlers.choose_language, pattern=r"^lang:"))
    application.add_handler(MessageHandler(private & filters.COMMAND, handlers.unknown_command))
    application.add_handler(
        MessageHandler(private & filters.TEXT & ~filters.COMMAND, handlers.handle_text)
    )
    application.add_error_handler(handlers.on_error)
    return application


def main() -> None:
    load_dotenv()
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    # Telegram API URLs contain the bot token; suppress dependency wire logs.
    for name in ("httpx", "httpcore", "telegram", "googletrans"):
        logging.getLogger(name).setLevel(logging.CRITICAL)
    try:
        settings = Settings.from_env()
    except ValueError as error:
        raise SystemExit(str(error)) from None
    application = create_application(settings)
    logging.getLogger(__name__).info("Starting polling. Press Ctrl+C to stop.")
    try:
        application.run_polling(allowed_updates=[Update.MESSAGE, Update.CALLBACK_QUERY])
    except Exception as error:
        logging.getLogger(__name__).error("Bot stopped (%s)", type(error).__name__)
        raise SystemExit(1) from None
