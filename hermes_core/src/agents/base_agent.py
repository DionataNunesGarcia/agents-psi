from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class BaseAgent(ABC):
    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt

    @abstractmethod
    async def process(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        ...

    def build_messages(
        self,
        message: str,
        history: Optional[List[Dict[str, str]]] = None,
    ) -> List[Dict[str, str]]:
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": self.system_prompt},
        ]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": message})
        return messages

    def get_crisis_response(self) -> str:
        return (
            "🛑 *Pare e leia com atenção.*\n\n"
            "Percebo que você está passando por um momento muito difícil. "
            "Embora eu possa ajudar com informações e acolhimento, "
            "*não substituo uma emergência real.*\n\n"
            "Se você está pensando em se machucar ou não se sente seguro(a), "
            "por favor, entre em contato com o *CVV (Centro de Valorização da Vida)* agora mesmo:\n\n"
            "📞 *Ligue 188* (disponível 24h, gratuito)\n"
            "💬 *Chat online:* www.cvv.org.br\n\n"
            "Se estiver em perigo imediato, ligue *190* (Polícia Militar) ou *192* (SAMU).\n\n"
            "*Você não está sozinho(a).*"
        )
