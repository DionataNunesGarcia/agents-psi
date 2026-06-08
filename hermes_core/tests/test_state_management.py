from unittest.mock import AsyncMock, patch

import pytest

from hermes_core.src.state.redis_manager import RedisManager


@pytest.fixture
def manager():
    return RedisManager(host="localhost", port=6379, db=9)


class TestRedisManager:
    def test_initial_state(self, manager):
        assert manager.host == "localhost"
        assert manager.port == 6379
        assert manager.db == 9
        assert manager.client is None

    @pytest.mark.asyncio
    async def test_connect_disconnect(self):
        mock_instance = AsyncMock()

        async def fake_from_url(*a, **kw):
            return mock_instance

        with patch("hermes_core.src.state.redis_manager.aioredis.from_url", side_effect=fake_from_url):
            mgr = RedisManager(host="localhost", port=16379, db=0)
            await mgr.connect()
            assert mgr.client is not None

            await mgr.disconnect()
            mock_instance.close.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_session_operations(self):
        mock_instance = AsyncMock()

        async def fake_from_url(*a, **kw):
            return mock_instance

        with patch("hermes_core.src.state.redis_manager.aioredis.from_url", side_effect=fake_from_url):
            mgr = RedisManager(host="localhost", port=16379, db=0)
            await mgr.connect()

            chat_id = 12345
            session_data = {"current_agent": "triage", "step": "greeting"}

            await mgr.set_session(chat_id, session_data, ttl=1800)
            mock_instance.setex.assert_called_once()
            call_args = mock_instance.setex.call_args[0]
            assert call_args[0] == f"session:{chat_id}"
            assert call_args[1] == 1800

            mock_instance.get.return_value = '{"current_agent": "triage", "step": "greeting"}'
            result = await mgr.get_session(chat_id)
            assert result == session_data

    @pytest.mark.asyncio
    async def test_message_history(self):
        mock_instance = AsyncMock()

        async def fake_from_url(*a, **kw):
            return mock_instance

        with patch("hermes_core.src.state.redis_manager.aioredis.from_url", side_effect=fake_from_url):
            mgr = RedisManager(host="localhost", port=16379, db=0)
            await mgr.connect()

            chat_id = 12345
            await mgr.append_message(chat_id, "user", "Olá")
            mock_instance.rpush.assert_called_once()
            mock_instance.expire.assert_called_once()

            mock_instance.lrange.return_value = [
                '{"role": "user", "content": "Olá"}',
            ]
            history = await mgr.get_history(chat_id, limit=10)
            assert len(history) == 1
            assert history[0]["role"] == "user"
            assert history[0]["content"] == "Olá"

    @pytest.mark.asyncio
    async def test_delete_session(self):
        mock_instance = AsyncMock()

        async def fake_from_url(*a, **kw):
            return mock_instance

        with patch("hermes_core.src.state.redis_manager.aioredis.from_url", side_effect=fake_from_url):
            mgr = RedisManager(host="localhost", port=16379, db=0)
            await mgr.connect()

            await mgr.delete_session(12345)
            mock_instance.delete.assert_called_once_with(
                "session:12345", "session:12345:history"
            )

    @pytest.mark.asyncio
    async def test_get_session_none_when_disconnected(self):
        mgr = RedisManager()
        result = await mgr.get_session(12345)
        assert result is None

    @pytest.mark.asyncio
    async def test_append_message_noop_when_disconnected(self):
        mgr = RedisManager()
        await mgr.append_message(12345, "user", "test")
        assert mgr.client is None
