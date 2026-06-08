import os

from telegram import Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters

from .handlers import handle_message, start_command, help_command
from .hermes_client import HermesClient
from .state import StateManager


def create_bot() -> Application:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    hermes_url = os.getenv("HERMES_CORE_URL", "http://hermes-core:18000")
    redis_host = os.getenv("REDIS_HOST", "redis-memory")
    redis_port = int(os.getenv("REDIS_PORT", "6379"))

    hermes = HermesClient(base_url=hermes_url)
    state = StateManager(host=redis_host, port=redis_port)

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.bot_data["hermes"] = hermes
    application.bot_data["state"] = state

    return application
