from fastapi.testclient import TestClient

from app.main import create_app
from app.models.leave import LeaveApiResult, LeaveRequest
from tests.integration.test_conversation import FakeLeaveApi, build_service


class FailingService:
    async def handle(self, session_id: str, message: str) -> object:
        raise RuntimeError("unexpected internal detail")


class TimeoutLeaveApi(FakeLeaveApi):
    async def submit(self, request: LeaveRequest) -> LeaveApiResult:
        self.calls.append(request)
        return LeaveApiResult(
            success=False,
            error_message="The leave service timed out. Please try again.",
        )


def test_index_renders_chat_interface() -> None:
    service, _ = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Internal Operations Assistant" in response.text
    assert 'id="chat-form"' in response.text
    assert 'id="message-input"' in response.text
    assert 'id="send-button"' in response.text
    assert 'id="loading"' in response.text


def test_browser_script_disables_consumed_confirmation_controls() -> None:
    service, _ = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        response = client.get("/static/app.js")

    assert response.status_code == 200
    assert 'querySelectorAll(".confirmation-actions button")' in response.text
    assert 'button.dataset.consumed = "true"' in response.text
    assert "button.disabled = true" in response.text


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


def test_chat_endpoint_rejects_malformed_body_with_structured_error() -> None:
    service, _ = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        response = client.post("/api/chat", json={"message": "Help me"})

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


def test_final_demonstration_sequence_over_http() -> None:
    service, api = build_service()
    with TestClient(create_app(conversation_service=service)) as client:
        annual = client.post(
            "/api/chat",
            json={
                "session_id": "manual-policy-annual",
                "message": "How many annual-leave days do employees receive?",
            },
        )
        sick = client.post(
            "/api/chat",
            json={
                "session_id": "manual-policy-sick",
                "message": (
                    "Do I need a medical certificate if I take three consecutive sick days?"
                ),
            },
        )
        maternity = client.post(
            "/api/chat",
            json={
                "session_id": "manual-policy-maternity",
                "message": "What is the maternity leave policy?",
            },
        )
        initial_leave = client.post(
            "/api/chat",
            json={
                "session_id": "manual-leave",
                "message": "I want annual leave from 2026-08-01 to 2026-08-05.",
            },
        )
        completed_leave = client.post(
            "/api/chat",
            json={"session_id": "manual-leave", "message": "eve.holt@reqres.in"},
        )
        corrected_leave = client.post(
            "/api/chat",
            json={
                "session_id": "manual-leave",
                "message": "Change the end date to 2026-08-06.",
            },
        )

        assert api.calls == []

        confirmed_leave = client.post(
            "/api/chat",
            json={"session_id": "manual-leave", "message": "confirm"},
        )

    assert annual.status_code == 200
    assert "15 days" in annual.json()["message"]
    assert [source["section"] for source in annual.json()["sources"]] == ["Annual Leave"]
    assert "12 days" not in annual.json()["message"]
    assert "remotely" not in annual.json()["message"]

    assert sick.status_code == 200
    assert "medical certificate is required" in sick.json()["message"]
    assert "exceeds 2 consecutive days" in sick.json()["message"]
    assert [source["section"] for source in sick.json()["sources"]] == ["Sick Leave"]

    assert maternity.status_code == 200
    assert "not available in the provided HR policies" in maternity.json()["message"]
    assert maternity.json()["sources"] == []

    assert initial_leave.status_code == 200
    assert initial_leave.json()["message"] == "I still need your employee email."
    assert initial_leave.json()["confirmation_required"] is False

    assert completed_leave.status_code == 200
    assert completed_leave.json()["confirmation_required"] is True
    assert "Employee email: eve.holt@reqres.in" in completed_leave.json()["message"]
    assert "Leave type: Annual" in completed_leave.json()["message"]
    assert "Start date: 2026-08-01" in completed_leave.json()["message"]
    assert "End date: 2026-08-05" in completed_leave.json()["message"]

    assert corrected_leave.status_code == 200
    assert corrected_leave.json()["confirmation_required"] is True
    assert "Employee email: eve.holt@reqres.in" in corrected_leave.json()["message"]
    assert "End date: 2026-08-06" in corrected_leave.json()["message"]

    assert confirmed_leave.status_code == 200
    assert confirmed_leave.json()["success"] is True
    assert "submitted successfully" in confirmed_leave.json()["message"]
    assert len(api.calls) == 1


def test_leave_timeout_returns_friendly_http_response_and_failed_state() -> None:
    api = TimeoutLeaveApi()
    service, _ = build_service(api)
    with TestClient(create_app(conversation_service=service)) as client:
        ready = client.post(
            "/api/chat",
            json={
                "session_id": "timeout-session",
                "message": ("Annual leave from 2026-08-01 to 2026-08-05 for user@example.com"),
            },
        )
        response = client.post(
            "/api/chat",
            json={"session_id": "timeout-session", "message": "confirm"},
        )

    assert ready.json()["confirmation_required"] is True
    assert response.status_code == 200
    assert response.json()["error"] is True
    assert response.json()["leave_status"] == "failed"
    assert response.json()["message"] == "The leave service timed out. Please try again."
    assert len(api.calls) == 1
