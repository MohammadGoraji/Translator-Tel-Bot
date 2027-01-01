from telegram.ext import CommandHandler, MessageHandler

from translator_bot.app import create_application
from translator_bot.config import Settings


def test_application_builds_without_network_or_environment():
    app = create_application(Settings("123456789:" + "x" * 35))
    handlers = app.handlers[0]
    commands = set().union(*(h.commands for h in handlers if isinstance(h, CommandHandler)))
    assert commands == {"start", "help", "translate", "stop", "fixpersian", "joke", "share"}
    assert any(isinstance(handler, MessageHandler) for handler in handlers)
    assert app.post_init is not None
