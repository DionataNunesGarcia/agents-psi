import asyncio
import logging
import os

from .bot import create_bot
from .long_polling import LongPollingRunner

logging.basicConfig(
    level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper()),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    logger.info("Iniciando Telegram Gateway...")

    application = create_bot()
    hermes = application.bot_data["hermes"]
    state = application.bot_data["state"]

    await hermes.start()
    await state.connect()

    try:
        runner = LongPollingRunner(application)
        await runner.run()
    finally:
        await hermes.stop()
        await state.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
