from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from gateways.telegram.src.hermes_client import HermesClient


@pytest.fixture
def client():
    return HermesClient(base_url="http://localhost:18000")


@pytest.mark.asyncio
async def test_start_stop(client):
    await client.start()
    assert client._client is not None
    await client.stop()
    assert client._client is None


@pytest.mark.asyncio
async def test_process_message(client):
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": "Olá! Como posso ajudar?", "is_crisis": False}
    mock_response.raise_for_status.return_value = None

    mock_http = MagicMock()
    mock_http.post = AsyncMock(return_value=mock_response)
    client._client = mock_http

    result = await client.process_message(chat_id=123, message="Bom dia!")
    assert result.response == "Olá! Como posso ajudar?"
    assert result.is_crisis is False


@pytest.mark.asyncio
async def test_send_notification(client):
    mock_response = MagicMock()
    mock_response.json.return_value = {"notification": "⚠️ Novo agendamento"}
    mock_response.raise_for_status.return_value = None

    mock_http = MagicMock()
    mock_http.post = AsyncMock(return_value=mock_response)
    client._client = mock_http

    result = await client.send_notification("new_appointment", {"patient": "João"})
    assert "⚠️" in result


@pytest.mark.asyncio
async def test_is_healthy(client):
    mock_http = MagicMock()
    mock_http.get = AsyncMock(return_value=MagicMock(status_code=200))
    client._client = mock_http

    result = await client.is_healthy()
    assert result is True


@pytest.mark.asyncio
async def test_is_healthy_false_when_not_started(client):
    assert await client.is_healthy() is False


@pytest.mark.asyncio
async def test_process_raises_if_not_started(client):
    with pytest.raises(RuntimeError, match="not started"):
        await client.process_message(chat_id=123, message="test")
