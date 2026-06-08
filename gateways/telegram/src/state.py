import json
from typing import Any, Dict, Optional

import redis.asyncio as aioredis


class StateManager:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 1):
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

    async def get_last_interaction(self, chat_id: int) -> Optional[Dict[str, Any]]:
        if not self._client:
            return None
        data = await self._client.get(f"gateway:{chat_id}")
        return json.loads(data) if data else None

    async def set_last_interaction(self, chat_id: int, data: Dict[str, Any], ttl: int = 300) -> None:
        if not self._client:
            return
        await self._client.setex(f"gateway:{chat_id}", ttl, json.dumps(data))
