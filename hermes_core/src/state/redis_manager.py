import json
from typing import Any, Dict, List, Optional

import redis.asyncio as aioredis


class RedisManager:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self.host = host
        self.port = port
        self.db = db
        self._client: Optional[aioredis.Redis] = None

    async def connect(self) -> None:
        self._client = await aioredis.from_url(
            f"redis://{self.host}:{self.port}/{self.db}",
            decode_responses=True,
        )

    async def disconnect(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None

    async def get_session(self, chat_id: int) -> Optional[Dict[str, Any]]:
        if not self._client:
            return None
        data = await self._client.get(f"session:{chat_id}")
        return json.loads(data) if data else None

    async def set_session(self, chat_id: int, data: Dict[str, Any], ttl: int = 1800) -> None:
        if not self._client:
            return
        key = f"session:{chat_id}"
        await self._client.setex(key, ttl, json.dumps(data))

    async def append_message(self, chat_id: int, role: str, content: str, ttl: int = 1800) -> None:
        if not self._client:
            return
        key = f"session:{chat_id}:history"
        entry = json.dumps({"role": role, "content": content})
        await self._client.rpush(key, entry)
        await self._client.expire(key, ttl)

    async def get_history(self, chat_id: int, limit: int = 50) -> List[Dict[str, str]]:
        if not self._client:
            return []
        key = f"session:{chat_id}:history"
        entries = await self._client.lrange(key, -limit, -1)
        return [json.loads(e) for e in entries]

    async def delete_session(self, chat_id: int) -> None:
        if not self._client:
            return
        await self._client.delete(f"session:{chat_id}", f"session:{chat_id}:history")

    @property
    def client(self) -> Optional[aioredis.Redis]:
        return self._client
