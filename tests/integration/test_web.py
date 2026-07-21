from fastapi.testclient import TestClient

from app.main import create_app
from tests.integration.test_conversation import build_service


class FailingService:
    async def handle(self, session_id: str, message: str) -> object:
        raise RuntimeError("unexpected internal detail")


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


def test_chat_endpoint_hides_unexpected_errors() -> None:
    with TestClient(
        create_app(conversation_service=FailingService()),
        raise_server_exceptions=False,
    ) as client:
        response = client.post(
            "/api/chat",
            json={"session_id": "web-session", "message": "Help me"},
        )

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "internal_error",
            "message": "Something went wrong. Please try again in a moment.",
        }
    }
    assert "unexpected internal detail" not in response.text
