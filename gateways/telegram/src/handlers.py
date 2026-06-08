import logging

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.message.reply_text(
        f"Olá, {user.first_name}! 👋\n\n"
        "Sou o assistente virtual da clínica de psicologia.\n\n"
        "Posso ajudar com:\n"
        "• Informações sobre atendimento\n"
        "• Agendamento de consultas\n"
        "• Dúvidas sobre valores e convênios\n\n"
        "Como posso ajudar você hoje?"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "ℹ️ *Comandos disponíveis:*\n\n"
        "/start — Iniciar atendimento\n"
        "/help — Ajuda\n\n"
        "Ou é só me enviar uma mensagem que eu respondo!"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    hermes = context.application.bot_data.get("hermes")
    if not hermes:
        await update.message.reply_text("Sistema temporariamente indisponível.")
        return

    user_text = update.message.text
    chat_id = update.effective_chat.id

    try:
        await update.message.chat.send_action("typing")

        result = await hermes.process_message(chat_id=chat_id, message=user_text)

        await update.message.reply_text(result.response, parse_mode="Markdown")
    except Exception as e:
        logger.error(f"Erro ao processar mensagem: {e}")
        await update.message.reply_text(
            "Desculpe, ocorreu um erro ao processar sua mensagem. "
            "Tente novamente mais tarde."
        )
