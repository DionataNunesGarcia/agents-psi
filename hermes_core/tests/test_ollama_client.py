from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from hermes_core.src.llm.ollama_client import OllamaClient


@pytest.fixture
def client():
    return OllamaClient(host="http://localhost:11434", model="llama3.1:8b")


def test_initialization(client):
    assert client.base_url == "http://localhost:11434"
    assert client.model == "llama3.1:8b"
    assert client._client is None


@pytest.mark.asyncio
async def test_start_stop(client):
    await client.start()
    assert client._client is not None
    await client.stop()
    assert client._client is None


@pytest.mark.asyncio
async def test_generate(client):
    mock_http = AsyncMock()
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": "Olá! Como posso ajudar?"}
    mock_http.post.return_value = mock_response

    client._client = mock_http
    result = await client.generate(prompt="Bom dia!", system_prompt="Seja educado.")
    assert result == "Olá! Como posso ajudar?"
    mock_http.post.assert_called_once()


@pytest.mark.asyncio
async def test_generate_raises_if_not_started(client):
    with pytest.raises(RuntimeError, match="not started"):
        await client.generate(prompt="test")


@pytest.mark.asyncio
async def test_chat(client):
    mock_http = AsyncMock()
    mock_response = MagicMock()
    mock_response.json.return_value = {"message": {"content": "Resposta do chat"}}
    mock_http.post.return_value = mock_response

    client._client = mock_http
    result = await client.chat(messages=[{"role": "user", "content": "Oi"}])
    assert result == "Resposta do chat"


@pytest.mark.asyncio
async def test_is_healthy_returns_true(client):
    mock_http = AsyncMock()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_http.get.return_value = mock_response

    client._client = mock_http
    result = await client.is_healthy()
    assert result is True


@pytest.mark.asyncio
async def test_is_healthy_returns_false_on_exception(client):
    mock_http = AsyncMock()
    mock_http.get.side_effect = Exception("Connection refused")
    client._client = mock_http
    result = await client.is_healthy()
    assert result is False


@pytest.mark.asyncio
async def test_is_healthy_returns_false_when_not_started(client):
    result = await client.is_healthy()
    assert result is False
