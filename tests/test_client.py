"""Тесты инициализации SDK-клиента и формы /send."""

from __future__ import annotations

import importlib
import os
import sys

import pytest


def test_client_initializes_when_api_key_present():
    """При наличии BOTIX_API_KEY singleton клиента создаётся без ошибок."""
    from app.botix_client import client

    import botix

    assert isinstance(client, botix.Client)


def test_client_raises_without_api_key(monkeypatch):
    """Без BOTIX_API_KEY импорт модуля должен падать с RuntimeError."""
    monkeypatch.delenv("BOTIX_API_KEY", raising=False)
    # Сбросить кеш модуля чтобы он переподтянул env при повторном импорте.
    sys.modules.pop("app.botix_client", None)
    sys.modules.pop("app.routes.send", None)
    sys.modules.pop("app", None)

    with pytest.raises(RuntimeError, match="BOTIX_API_KEY"):
        importlib.import_module("app.botix_client")

    # Восстановить состояние для следующих тестов.
    os.environ["BOTIX_API_KEY"] = "btx_live_test_dummy_key"
    sys.modules.pop("app.botix_client", None)
    sys.modules.pop("app.routes.send", None)
    sys.modules.pop("app", None)


def test_send_get_returns_form(client):
    """GET /send отдаёт HTML-форму."""
    response = client.get("/send")
    assert response.status_code == 200
    assert b"<form" in response.data
    assert "BOTIX".encode() in response.data


def test_send_post_validates_required_fields(client):
    """POST /send без contact_id/text — 400."""
    response = client.post("/send", data={})
    assert response.status_code == 400
    assert response.get_json()["ok"] is False


def test_send_post_validates_numeric_contact_id(client):
    """POST /send с нечисловым contact_id — 400."""
    response = client.post("/send", data={"contact_id": "abc", "text": "hi"})
    assert response.status_code == 400
    body = response.get_json()
    assert body["ok"] is False
    assert "contact_id" in body["error"]
