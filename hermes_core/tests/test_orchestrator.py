from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from hermes_core.src.orchestrator import Orchestrator


@pytest.fixture
def orchestrator():
    llm = AsyncMock()
    state = AsyncMock()
    detector = MagicMock()
    return Orchestrator(llm=llm, state=state, detector=detector)


@pytest.mark.asyncio
async def test_crisis_detected_returns_cvv(orchestrator):
    orchestrator.detector.is_crisis.return_value = True
    response = await orchestrator.process_message(chat_id=123, message="quero me matar")
    assert "CVV" in response
    assert "188" in response
    orchestrator.llm.chat.assert_not_called()


@pytest.mark.asyncio
async def test_normal_message_calls_llm(orchestrator):
    orchestrator.detector.is_crisis.return_value = False
    orchestrator.state.get_session.return_value = None
    orchestrator.state.get_history.return_value = []
    orchestrator.llm.chat.return_value = "Olá! Como posso ajudar?"

    response = await orchestrator.process_message(chat_id=123, message="Bom dia!")
    assert response == "Olá! Como posso ajudar?"
    orchestrator.llm.chat.assert_called_once()


@pytest.mark.asyncio
async def test_scheduler_routing(orchestrator):
    orchestrator.detector.is_crisis.return_value = False
    orchestrator.state.get_session.return_value = {"current_agent": "triage"}
    orchestrator.state.get_history.return_value = []
    orchestrator.llm.chat.return_value = "Vou te direcionar para agendamento."

    response = await orchestrator.process_message(chat_id=123, message="Quero agendar uma consulta")
    assert response == "Vou te direcionar para agendamento."

    call_args = orchestrator.state.set_session.call_args
    assert call_args is not None
    session_data = call_args[0][1]
    assert session_data["current_agent"] == "scheduler"


@pytest.mark.asyncio
async def test_generate_notification(orchestrator):
    orchestrator.llm.chat.return_value = "⚠️ Novo agendamento: João Silva, Terça 14h"
    result = await orchestrator.generate_notification("new_appointment", {
        "patient": "João Silva",
        "date": "Terça 14h",
    })
    assert "⚠️" in result
    assert "João" in result


@pytest.mark.asyncio
async def test_continues_with_same_agent(orchestrator):
    orchestrator.detector.is_crisis.return_value = False
    orchestrator.state.get_session.return_value = {"current_agent": "scheduler"}
    orchestrator.state.get_history.return_value = []
    orchestrator.llm.chat.return_value = "Qual horário prefere?"

    response = await orchestrator.process_message(chat_id=123, message="Prefiro de manhã")
    assert response == "Qual horário prefere?"

    call_args = orchestrator.state.set_session.call_args
    session_data = call_args[0][1]
    assert session_data["current_agent"] == "scheduler"
