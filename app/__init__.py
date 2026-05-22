"""Flask-приложение — пример интеграции BOTIX Public API.

Точка входа — :func:`create_app` (паттерн application factory). Регистрирует
два blueprint'а: приём webhook от BOTIX и форму отправки сообщения через SDK.
"""

from __future__ import annotations

from flask import Flask


def create_app() -> Flask:
    app = Flask(__name__)

    from app.routes import send, webhook

    app.register_blueprint(webhook.bp)
    app.register_blueprint(send.bp)

    return app
