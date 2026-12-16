import pytest

from redactie import settings


def test_require_returns_value(monkeypatch):
    monkeypatch.setenv("EXEMPLU", " abc ")
    assert settings.require("EXEMPLU") == "abc"


def test_require_names_missing_variable(monkeypatch):
    monkeypatch.delenv("EXEMPLU", raising=False)
    with pytest.raises(settings.SettingsError, match="EXEMPLU"):
        settings.require("EXEMPLU")
