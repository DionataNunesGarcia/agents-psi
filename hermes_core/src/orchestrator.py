from typing import Any, Dict, List, Optional

from .agents.notifier_agent import NotifierAgent
from .agents.scheduler_agent import SchedulerAgent
from .agents.triage_agent import TriageAgent
from .llm.ollama_client import OllamaClient
from .state.redis_manager import RedisManager
from .tools.crisis_detector import CrisisDetector


class Orchestrator:
    def __init__(self, llm: OllamaClient, state: RedisManager, detector: CrisisDetector):
        self.llm = llm
        self.state = state
        self.detector = detector
        self.triage = TriageAgent()
        self.scheduler = SchedulerAgent()
        self.notifier = NotifierAgent()

    async def process_message(self, chat_id: int, message: str) -> str:
        is_crisis = self.detector.is_crisis(message)

        if is_crisis:
            return self.triage.get_crisis_response()

        session = await self.state.get_session(chat_id)
        history = await self.state.get_history(chat_id)
        current_agent = (session or {}).get("current_agent", "triage")

        agent_map = {
            "triage": self.triage,
            "scheduler": self.scheduler,
            "notifier": self.notifier,
        }
        agent = agent_map.get(current_agent, self.triage)
        context = {"current_agent": current_agent, **(session or {})}

        response = await self._generate_response(agent, message, context, history)

        router_keywords = {
            "scheduler": ["agendar", "marcar", "horário", "consulta", "agendamento", "disponível"],
            "triage": ["triage", "recepcionista", "informação", "dúvida", "valor", "preço", "convênio"],
        }

        new_agent = current_agent
        msg_lower = message.lower()
        if current_agent == "triage":
            if any(kw in msg_lower for kw in router_keywords["scheduler"]):
                new_agent = "scheduler"

        await self.state.append_message(chat_id, "user", message)
        await self.state.append_message(chat_id, "assistant", response)
        await self.state.set_session(chat_id, {"current_agent": new_agent})

        return response

    async def _generate_response(
        self,
        agent: Any,
        message: str,
        context: Dict[str, Any],
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        agent_response = await agent.process(message, context, history)
        if agent_response:
            return agent_response

        messages = agent.build_messages(message, history)
        return await self.llm.chat(messages=messages, system_prompt=agent.system_prompt)

    async def generate_notification(self, event_type: str, details: Dict[str, str]) -> str:
        message = f"Tipo: {event_type}\n" + "\n".join(f"{k}: {v}" for k, v in details.items())
        return await self.llm.chat(
            messages=[{"role": "user", "content": message}],
            system_prompt=self.notifier.system_prompt,
        )
