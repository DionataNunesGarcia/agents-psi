from fastapi.testclient import TestClient

from hermes_core.src.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data


def test_process_returns_response():
    response = client.post("/process", json={"chat_id": 123, "message": "Bom dia!"})
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "is_crisis" in data


def test_notify_returns_notification():
    response = client.post("/notify", json={
        "event_type": "new_appointment",
        "details": {"patient": "João", "date": "Terça 14h"},
    })
    assert response.status_code == 200
    data = response.json()
    assert "notification" in data
