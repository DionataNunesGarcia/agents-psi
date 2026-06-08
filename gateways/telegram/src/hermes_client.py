import logging
from typing import Any, Dict, Optional

import httpx
from pydantic import BaseModel


class ProcessResponse(BaseModel):
    response: str
    is_crisis: bool = False


logger = logging.getLogger(__name__)


class HermesClient:
    def __init__(self, base_url: str, timeout: int = 60):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None

    async def start(self) -> None:
        self._client = httpx.AsyncClient(base_url=self.base_url, timeout=self.timeout)

    async def stop(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None

    async def process_message(self, chat_id: int, message: str) -> ProcessResponse:
        if not self._client:
            raise RuntimeError("HermesClient not started")

        response = await self._client.post(
            "/process",
            json={"chat_id": chat_id, "message": message},
        )
        response.raise_for_status()
        data = response.json()
        return ProcessResponse(**data)

    async def send_notification(self, event_type: str, details: Dict[str, str]) -> str:
        if not self._client:
            raise RuntimeError("HermesClient not started")

        response = await self._client.post(
            "/notify",
            json={"event_type": event_type, "details": details},
        )
        response.raise_for_status()
        data = response.json()
        return data["notification"]

    async def is_healthy(self) -> bool:
        if not self._client:
            return False
        try:
            response = await self._client.get("/health")
            return response.status_code == 200
        except Exception:
            return False
