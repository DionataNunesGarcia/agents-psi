import pytest

from hermes_core.src.agents.triage_agent import TriageAgent
from hermes_core.src.agents.scheduler_agent import SchedulerAgent
from hermes_core.src.agents.notifier_agent import NotifierAgent


class TestTriageAgent:
    @pytest.fixture
    def agent(self):
        return TriageAgent()

    def test_agent_name(self, agent):
        assert agent.name == "triage"

    def test_system_prompt_has_cvv(self, agent):
        assert "CVV" in agent.system_prompt
        assert "188" in agent.system_prompt

    def test_system_prompt_prohibits_therapy(self, agent):
        assert "NUNCA faça terapia" in agent.system_prompt
        assert "NUNCA faça diagnósticos" in agent.system_prompt

    @pytest.mark.asyncio
    async def test_crisis_returns_immediate_response(self, agent):
        result = await agent.process("quero me matar", {"is_crisis": True})
        assert "188" in result
        assert "CVV" in result

    @pytest.mark.asyncio
    async def test_crisis_returns_immediate_response_without_context(self, agent):
        result = await agent.process("quero me matar", {"is_crisis": True})
        assert "CVV" in result

    @pytest.mark.asyncio
    async def test_empty_response_without_crisis(self, agent):
        result = await agent.process("Bom dia!", {"is_crisis": False})
        assert result == ""


class TestSchedulerAgent:
    @pytest.fixture
    def agent(self):
        return SchedulerAgent()

    def test_agent_name(self, agent):
        assert agent.name == "scheduler"

    def test_system_prompt_has_google_meet(self, agent):
        assert "Google Meet" in agent.system_prompt or "Meet" in agent.system_prompt

    def test_system_prompt_has_cvv(self, agent):
        assert "CVV" in agent.system_prompt
        assert "188" in agent.system_prompt

    @pytest.mark.asyncio
    async def test_crisis_response(self, agent):
        result = await agent.process("quero me matar", {"is_crisis": True})
        assert "CVV" in result

    @pytest.mark.asyncio
    async def test_empty_response_without_crisis(self, agent):
        result = await agent.process("Quero agendar", {"is_crisis": False})
        assert result == ""


class TestNotifierAgent:
    @pytest.fixture
    def agent(self):
        return NotifierAgent()

    def test_agent_name(self, agent):
        assert agent.name == "notifier"

    def test_system_prompt_has_emojis(self, agent):
        for emoji in ["⚠️", "❌", "🔄"]:
            assert emoji in agent.system_prompt

    @pytest.mark.asyncio
    async def test_empty_response(self, agent):
        result = await agent.process("Novo agendamento")
        assert result == ""
