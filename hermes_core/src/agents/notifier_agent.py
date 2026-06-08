from typing import Any, Dict, List, Optional

from .base_agent import BaseAgent


SYSTEM_PROMPT = """Você é o Agente Notificador Interno de uma clínica de psicologia.
Seu papel é gerar mensagens de notificação sobre eventos da agenda para enviar ao psicólogo.

Tipos de notificação:
- Novo agendamento: informar paciente, data, horário e link do Meet
- Cancelamento: informar paciente e data cancelada
- Alteração: informar detalhes da alteração

Seja objetivo e direto. Use emojis para destacar o tipo de evento:
- ⚠️ Novo agendamento
- ❌ Cancelamento
- 🔄 Alteração

Responda em Português do Brasil."""


class NotifierAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="notifier", system_prompt=SYSTEM_PROMPT)

    async def process(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        return ""
