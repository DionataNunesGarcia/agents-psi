from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


class GoogleCalendarMock:
    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self._next_id = 1

    def list_available_slots(
        self,
        calendar_id: str,
        date: Optional[str] = None,
        duration_minutes: int = 50,
    ) -> List[Dict[str, str]]:
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        base = [
            {"start": f"{date}T08:00:00", "end": f"{date}T08:50:00"},
            {"start": f"{date}T09:00:00", "end": f"{date}T09:50:00"},
            {"start": f"{date}T10:00:00", "end": f"{date}T10:50:00"},
            {"start": f"{date}T11:00:00", "end": f"{date}T11:50:00"},
            {"start": f"{date}T14:00:00", "end": f"{date}T14:50:00"},
            {"start": f"{date}T15:00:00", "end": f"{date}T15:50:00"},
            {"start": f"{date}T16:00:00", "end": f"{date}T16:50:00"},
        ]

        booked_starts = {e["start"] for e in self.events}
        return [s for s in base if s["start"] not in booked_starts]

    def book_slot(
        self,
        calendar_id: str,
        start: str,
        end: str,
        patient_name: str,
        patient_phone: str,
        patient_email: str,
    ) -> Dict[str, Any]:
        event = {
            "id": str(self._next_id),
            "summary": f"Consulta - {patient_name}",
            "start": {"dateTime": start, "timeZone": "America/Sao_Paulo"},
            "end": {"dateTime": end, "timeZone": "America/Sao_Paulo"},
            "attendees": [{"email": patient_email}],
            "hangoutLink": f"https://meet.google.com/mock-{self._next_id:03d}",
            "status": "confirmed",
        }
        self._next_id += 1
        self.events.append(event)
        return event

    def cancel_event(self, event_id: str) -> bool:
        for i, e in enumerate(self.events):
            if e["id"] == event_id:
                self.events.pop(i)
                return True
        return False

    def reset(self) -> None:
        self.events.clear()
        self._next_id = 1
