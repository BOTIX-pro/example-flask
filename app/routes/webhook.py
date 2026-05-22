"""Blueprint приёма webhook от BOTIX.

BOTIX подписывает каждое событие HMAC-SHA256 над сырым телом запроса и кладёт
результат в заголовок ``X-Botix-Signature``. Также передаются:

* ``X-Botix-Event`` — имя события (``message.created``, ``contact.created``, …)
* ``X-Botix-Request-Id`` — уникальный ID для логов
* ``timestamp`` в теле — UNIX-секунды, используем для replay-защиты

Контракт ответа: 200 — принято, 401 — отклонено (плохая подпись / устарело),
400 — невалидный JSON. Тело — всегда JSON.
"""

from __future__ import annotations

import json
import os
import time

from flask import Blueprint, current_app, jsonify, request

import botix

bp = Blueprint("webhook", __name__)

# Максимальный возраст события — 5 минут. Дольше = replay-атака или сбой часов.
MAX_EVENT_AGE_SECONDS = 300


@bp.route("/webhook/botix", methods=["POST"])
def receive():
    secret = os.environ.get("BOTIX_WEBHOOK_SECRET")
    if not secret:
        return jsonify({"error": "webhook secret not configured"}), 500

    signature = request.headers.get("X-Botix-Signature", "")
    raw_body = request.get_data()  # сырое тело — обязательно, не request.json

    if not raw_body:
        return jsonify({"error": "empty body"}), 400

    if not botix.verify_webhook(raw_body, signature, secret):
        return jsonify({"error": "invalid signature"}), 401

    try:
        event = json.loads(raw_body)
    except json.JSONDecodeError:
        return jsonify({"error": "invalid json"}), 400

    # Replay-защита: timestamp не старше 5 минут.
    timestamp = event.get("timestamp", 0)
    if not isinstance(timestamp, (int, float)) or time.time() - timestamp > MAX_EVENT_AGE_SECONDS:
        return jsonify({"error": "event too old"}), 401

    event_name = request.headers.get("X-Botix-Event") or event.get("event", "unknown")
    request_id = request.headers.get("X-Botix-Request-Id", "-")
    current_app.logger.info("[BOTIX %s] %s %s", request_id, event_name, event.get("data"))

    return jsonify({"received": True}), 200
