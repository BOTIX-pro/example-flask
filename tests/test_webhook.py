"""Тесты приёмника webhook от BOTIX.

Проверяем верификацию подписи, replay-защиту и корректную обработку
краевых случаев (пустое body, битый JSON).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time


def _sign(body: bytes, secret: str) -> str:
    return hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def _make_event(**overrides):
    event = {
        "event": "message.created",
        "timestamp": int(time.time()),
        "data": {"id": 123, "contact_id": 42, "text": "hi"},
    }
    event.update(overrides)
    return event


def test_valid_signature_returns_200(client, webhook_secret):
    body = json.dumps(_make_event()).encode()
    signature = _sign(body, webhook_secret)

    response = client.post(
        "/webhook/botix",
        data=body,
        headers={
            "X-Botix-Signature": signature,
            "X-Botix-Event": "message.created",
            "X-Botix-Request-Id": "req_test_1",
            "Content-Type": "application/json",
        },
    )
    assert response.status_code == 200
    assert response.get_json() == {"received": True}


def test_invalid_signature_returns_401(client, webhook_secret):
    body = json.dumps(_make_event()).encode()

    response = client.post(
        "/webhook/botix",
        data=body,
        headers={"X-Botix-Signature": "deadbeef", "Content-Type": "application/json"},
    )
    assert response.status_code == 401
    assert response.get_json() == {"error": "invalid signature"}


def test_missing_signature_header_returns_401(client, webhook_secret):
    body = json.dumps(_make_event()).encode()

    response = client.post("/webhook/botix", data=body)
    assert response.status_code == 401


def test_old_timestamp_returns_401(client, webhook_secret):
    body = json.dumps(_make_event(timestamp=int(time.time()) - 3600)).encode()
    signature = _sign(body, webhook_secret)

    response = client.post(
        "/webhook/botix",
        data=body,
        headers={"X-Botix-Signature": signature, "Content-Type": "application/json"},
    )
    assert response.status_code == 401
    assert response.get_json() == {"error": "event too old"}


def test_empty_body_returns_400(client):
    response = client.post("/webhook/botix", data=b"")
    assert response.status_code == 400
    assert response.get_json() == {"error": "empty body"}


def test_invalid_json_returns_400(client, webhook_secret):
    body = b"not a json {"
    signature = _sign(body, webhook_secret)

    response = client.post(
        "/webhook/botix",
        data=body,
        headers={"X-Botix-Signature": signature, "Content-Type": "application/json"},
    )
    assert response.status_code == 400
    assert response.get_json() == {"error": "invalid json"}


def test_missing_timestamp_returns_401(client, webhook_secret):
    # Событие без timestamp — должно быть отбито replay-защитой.
    event = {"event": "message.created", "data": {}}
    body = json.dumps(event).encode()
    signature = _sign(body, webhook_secret)

    response = client.post(
        "/webhook/botix",
        data=body,
        headers={"X-Botix-Signature": signature, "Content-Type": "application/json"},
    )
    assert response.status_code == 401
    assert response.get_json() == {"error": "event too old"}
