from unittest.mock import AsyncMock, MagicMock

import pytest

from hermes_core.src.llm.openai_client import OpenAIClient


@pytest.fixture
def client():
    return OpenAIClient(base_url="http://127.0.0.1:11500/v1", model="opencode-go/deepseek-v4-flash")


def test_initialization(client):
    assert client.base_url == "http://127.0.0.1:11500/v1"
    assert client.model == "opencode-go/deepseek-v4-flash"
    assert client._client is None


@pytest.mark.asyncio
async def test_start_stop(client):
    await client.start()
    assert client._client is not None
    await client.stop()
    assert client._client is None


@pytest.mark.asyncio
async def test_chat(client):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "Olá! Como posso ajudar?"}}]
    }

    mock_http = MagicMock()
    mock_http.post = AsyncMock(return_value=mock_response)

    client._client = mock_http
    result = await client.chat(
        messages=[{"role": "user", "content": "Bom dia!"}],
        system_prompt="Seja educado.",
    )
    assert result == "Olá! Como posso ajudar?"

    mock_http.post.assert_called_once()
    payload = mock_http.post.call_args[1]["json"]
    assert payload["model"] == "opencode-go/deepseek-v4-flash"
    assert payload["temperature"] == 0.7


@pytest.mark.asyncio
async def test_chat_raises_if_not_started(client):
    with pytest.raises(RuntimeError, match="not started"):
        await client.chat(messages=[{"role": "user", "content": "test"}])


@pytest.mark.asyncio
async def test_is_healthy_returns_true(client):
    mock_http = MagicMock()
    mock_http.get = AsyncMock(return_value=MagicMock(status_code=200))

    client._client = mock_http
    result = await client.is_healthy()
    assert result is True


@pytest.mark.asyncio
async def test_is_healthy_returns_false_on_exception(client):
    mock_http = MagicMock()
    mock_http.get = AsyncMock(side_effect=Exception("Connection refused"))

    client._client = mock_http
    result = await client.is_healthy()
    assert result is False


@pytest.mark.asyncio
async def test_is_healthy_returns_false_when_not_started(client):
    result = await client.is_healthy()
    assert result is False
