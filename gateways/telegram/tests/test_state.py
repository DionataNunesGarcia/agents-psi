from unittest.mock import AsyncMock, MagicMock

import pytest

from gateways.telegram.src.state import StateManager


@pytest.fixture
def manager():
    return StateManager(host="localhost", port=6379, db=9)


def test_initial_state(manager):
    assert manager.db == 9
    assert manager._client is None


@pytest.mark.asyncio
async def test_connect_disconnect():
    mock_instance = AsyncMock()

    async def fake_from_url(*a, **kw):
        return mock_instance

    with pytest.MonkeyPatch.context() as mp:
        import redis.asyncio as aioredis
        mp.setattr(aioredis, "from_url", fake_from_url)
        mgr = StateManager(host="localhost", port=16379, db=0)
        await mgr.connect()
        assert mgr._client is not None
        await mgr.disconnect()
        mock_instance.close.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_last_interaction():
    mock_instance = AsyncMock()
    mock_instance.get.return_value = '{"step": "greeting"}'

    async def fake_from_url(*a, **kw):
        return mock_instance

    with pytest.MonkeyPatch.context() as mp:
        import redis.asyncio as aioredis
        mp.setattr(aioredis, "from_url", fake_from_url)
        mgr = StateManager(host="localhost", port=16379, db=0)
        await mgr.connect()
        result = await mgr.get_last_interaction(12345)
        assert result == {"step": "greeting"}


@pytest.mark.asyncio
async def test_set_last_interaction():
    mock_instance = AsyncMock()

    async def fake_from_url(*a, **kw):
        return mock_instance

    with pytest.MonkeyPatch.context() as mp:
        import redis.asyncio as aioredis
        mp.setattr(aioredis, "from_url", fake_from_url)
        mgr = StateManager(host="localhost", port=16379, db=0)
        await mgr.connect()
        await mgr.set_last_interaction(12345, {"step": "hello"}, ttl=300)
        mock_instance.setex.assert_called_once()
        args = mock_instance.setex.call_args[0]
        assert args[0] == "gateway:12345"
        assert args[1] == 300


@pytest.mark.asyncio
async def test_get_none_when_disconnected():
    mgr = StateManager()
    result = await mgr.get_last_interaction(123)
    assert result is None
