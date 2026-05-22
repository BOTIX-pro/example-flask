"""Blueprint формы отправки сообщения через BOTIX SDK.

* ``GET  /send`` — HTML-форма (contact_id, channel, text)
* ``POST /send`` — отправка через ``client.messages.send(...)``

Возврат JSON-ответом со всеми полями ``Message`` из API. На любой ApiException
из SDK возвращаем 502 с телом ошибки от BOTIX.
"""

from __future__ import annotations

from flask import Blueprint, jsonify, render_template, request

import botix

from app.botix_client import client

bp = Blueprint("send", __name__)


@bp.route("/send", methods=["GET", "POST"])
def send():
    if request.method == "GET":
        return render_template("send_form.html")

    contact_id_raw = request.form.get("contact_id", "").strip()
    text = request.form.get("text", "").strip()
    channel = (request.form.get("channel") or "").strip() or None

    if not contact_id_raw or not text:
        return jsonify({"ok": False, "error": "contact_id и text обязательны"}), 400

    try:
        contact_id = int(contact_id_raw)
    except ValueError:
        return jsonify({"ok": False, "error": "contact_id должен быть числом"}), 400

    try:
        response = client.messages.send(
            contact_id=contact_id,
            content=text,
            channel=channel,
        )
    except botix.ApiException as e:
        return jsonify({"ok": False, "error": str(e), "status": e.status}), 502

    payload = response.data
    if hasattr(payload, "to_dict"):
        payload = payload.to_dict()

    return jsonify(
        {
            "ok": True,
            "replayed": response.replayed,
            "data": payload,
        }
    )
