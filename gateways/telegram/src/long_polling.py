import asyncio
import logging

from telegram.ext import Application

logger = logging.getLogger(__name__)


class LongPollingRunner:
    def __init__(self, application: Application):
        self.application = application

    async def run(self) -> None:
        logger.info("Inicializando bot Telegram (Long Polling)...")
        await self.application.initialize()
        logger.info("Bot inicializado. Iniciando polling...")
        await self.application.start()
        logger.info("Polling ativo. Aguardando mensagens...")
        await self.application.updater.start_polling()

        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            logger.info("Polling cancelado. Encerrando...")
        finally:
            await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
