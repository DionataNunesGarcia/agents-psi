from typing import Any, Dict, List, Optional


class TelegramMock:
    def __init__(self):
        self.sent_messages: List[Dict[str, Any]] = []
        self.outbound_queue: List[Dict[str, Any]] = []

    def add_incoming(self, chat_id: int, text: str) -> None:
        self.outbound_queue.append({"chat_id": chat_id, "text": text})

    def get_incoming(self) -> Optional[Dict[str, Any]]:
        if not self.outbound_queue:
            return None
        return self.outbound_queue.pop(0)

    def send_message(self, chat_id: int, text: str) -> Dict[str, Any]:
        msg = {"chat_id": chat_id, "text": text, "message_id": len(self.sent_messages) + 1}
        self.sent_messages.append(msg)
        return msg

    def get_sent_messages(self, chat_id: Optional[int] = None) -> List[Dict[str, Any]]:
        if chat_id is None:
            return self.sent_messages
        return [m for m in self.sent_messages if m["chat_id"] == chat_id]

    def last_message(self, chat_id: Optional[int] = None) -> Optional[str]:
        msgs = self.get_sent_messages(chat_id)
        if not msgs:
            return None
        return msgs[-1]["text"]

    def reset(self) -> None:
        self.sent_messages.clear()
        self.outbound_queue.clear()
