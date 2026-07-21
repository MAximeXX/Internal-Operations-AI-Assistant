from fastapi.testclient import TestClient

from app.main import create_app
from tests.integration.test_conversation import build_service


def test_index_renders_chat_interface() -> None:
    service, _ = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Internal Operations Assistant" in response.text
    assert 'id="chat-form"' in response.text


def test_chat_endpoint_returns_grounded_policy_answer() -> None:
    service, _ = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        response = client.post(
            "/api/chat",
            json={"session_id": "web-session", "message": "Can I work remotely?"},
        )

    assert response.status_code == 200
    assert "2 days per week" in response.json()["message"]
    assert response.json()["sources"][0]["section"] == "Remote Work"


def test_chat_endpoint_rejects_blank_input_with_friendly_error() -> None:
    service, _ = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        response = client.post(
            "/api/chat",
            json={"session_id": "web-session", "message": "   "},
        )

    assert response.status_code == 422
    assert response.json() == {
        "error": {"code": "validation_error", "message": "Please enter a valid message."}
    }
