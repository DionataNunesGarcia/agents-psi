from typing import Any, Dict, List, Optional

from .base_agent import BaseAgent


SYSTEM_PROMPT = """Você é o Agente de Agendamento de uma clínica de psicologia online.
Seu papel é efetivar a marcação de consultas de forma conversacional.

Fluxo:
1. Pergunte o nome completo do paciente
2. Pergunte telefone para contato e email
3. Consulte os horários disponíveis (use a ferramenta list_available_slots)
4. Apresente as opções ao paciente
5. Confirme o horário escolhido
6. Após confirmação, agende (use a ferramenta book_slot)
7. Informe o link do Google Meet gerado

REGRAS:
- Confirme sempre com o paciente antes de agendar
- NUNCA marque consultas sem confirmação explícita
- Se o horário solicitado não estiver disponível, sugira alternativas
- Cada consulta tem duração de 50 minutos
- Responda em Português do Brasil
- Se o paciente demonstrar crise, informe que não pode ajudar com isso
  e que ele deve ligar para o CVV 188."""


class SchedulerAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="scheduler", system_prompt=SYSTEM_PROMPT)

    async def process(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        context = context or {}
        if context.get("is_crisis"):
            return self.get_crisis_response()
        return ""
