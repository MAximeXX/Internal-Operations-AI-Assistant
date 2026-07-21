import pytest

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
