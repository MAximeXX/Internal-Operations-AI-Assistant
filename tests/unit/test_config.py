import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_reqres_api_key_environment_name_is_supported(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LEAVE_API_KEY", raising=False)
    monkeypatch.setenv("REQRES_API_KEY", "configured-placeholder")

    settings = Settings(_env_file=None)

    assert settings.leave_api_key == "configured-placeholder"
    assert "configured-placeholder" not in repr(settings)


def test_legacy_leave_api_key_environment_name_remains_supported(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("REQRES_API_KEY", raising=False)
    monkeypatch.setenv("LEAVE_API_KEY", "legacy-placeholder")

    settings = Settings(_env_file=None)

    assert settings.leave_api_key == "legacy-placeholder"


def test_demo_mode_and_timeout_are_validated() -> None:
    assert Settings(_env_file=None, demo_mode="success").demo_mode == "success"

    with pytest.raises(ValidationError):
        Settings(_env_file=None, demo_mode="unlabeled")
    with pytest.raises(ValidationError):
        Settings(_env_file=None, request_timeout_seconds=0)


def test_openai_mode_requires_a_key() -> None:
    with pytest.raises(ValidationError, match="OPENAI_API_KEY"):
        Settings(_env_file=None, llm_provider="openai", openai_api_key=None)
