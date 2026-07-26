import httpx
import pytest

from app.models.leave import LeaveRequest
from app.services.leave_api import DemoLeaveApiClient, HttpLeaveApiClient

URL = "https://reqres.in/api/users"
REQUEST = LeaveRequest(
    employee_email="user@example.com",
    leave_type="Annual",
    start_date="2026-08-01",
    end_date="2026-08-05",
)


async def submit_with_handler(handler: httpx.MockTransport, api_key: str | None = None) -> object:
    async with httpx.AsyncClient(transport=handler) as http_client:
        client = HttpLeaveApiClient(
            URL,
            timeout_seconds=1,
            client=http_client,
            api_key=api_key,
        )
        return await client.submit(REQUEST)


async def test_successful_leave_submission_maps_response() -> None:
    def success(request: httpx.Request) -> httpx.Response:
        assert request.headers["x-api-key"] == "test-key"
        assert request.read().decode() == (
            '{"email":"user@example.com","leave_type":"Annual",'
            '"start_date":"2026-08-01","end_date":"2026-08-05"}'
        )
        return httpx.Response(
            201,
            json={"id": "123", "createdAt": "2026-07-21T13:42:12.000Z"},
        )

    result = await submit_with_handler(httpx.MockTransport(success), api_key="test-key")

    assert result.success is True
    assert result.reference_id == "123"


async def test_api_key_header_is_omitted_when_not_configured() -> None:
    def success(request: httpx.Request) -> httpx.Response:
        assert "x-api-key" not in request.headers
        return httpx.Response(
            201,
            json={"id": "123", "createdAt": "2026-07-21T13:42:12.000Z"},
        )

    result = await submit_with_handler(httpx.MockTransport(success))

    assert result.success is True


@pytest.mark.parametrize(
    ("exception_type", "expected"),
    [
        (httpx.ReadTimeout, "timed out"),
        (httpx.ConnectError, "unreachable"),
    ],
)
async def test_leave_api_transport_failures(exception_type: type[Exception], expected: str) -> None:
    def fail(request: httpx.Request) -> httpx.Response:
        raise exception_type("failure", request=request)

    result = await submit_with_handler(httpx.MockTransport(fail))

    assert result.success is False
    assert expected in result.error_message


async def test_non_2xx_response_is_failure() -> None:
    result = await submit_with_handler(
        httpx.MockTransport(lambda request: httpx.Response(503, json={"error": "unavailable"}))
    )

    assert result.success is False
    assert result.status_code == 503
    assert "rejected" in result.error_message


async def test_invalid_json_response_is_failure() -> None:
    result = await submit_with_handler(
        httpx.MockTransport(lambda request: httpx.Response(201, text="not-json"))
    )

    assert result.success is False
    assert "invalid response" in result.error_message


@pytest.mark.parametrize(
    "payload",
    [
        {"createdAt": "2026-07-21T13:42:12.000Z"},
        {"id": "123"},
    ],
)
async def test_missing_expected_response_fields_are_failure(payload: dict[str, str]) -> None:
    result = await submit_with_handler(
        httpx.MockTransport(lambda request: httpx.Response(201, json=payload))
    )

    assert result.success is False
    assert "invalid response" in result.error_message


async def test_demo_leave_client_labels_success_without_network() -> None:
    result = await DemoLeaveApiClient().submit(REQUEST)

    assert result.success is True
    assert result.mocked is True
    assert result.reference_id == "DEMO-LEAVE-001"


async def test_demo_leave_client_can_simulate_timeout() -> None:
    result = await DemoLeaveApiClient(simulate_timeout=True).submit(REQUEST)

    assert result.success is False
    assert result.mocked is True
    assert "Mock demo result" in result.error_message
    assert "No request was sent to ReqRes" in result.error_message
