"""Общие фикстуры pytest.

* Подкладываем тестовые ENV ДО импорта приложения, иначе ``app.botix_client``
  упадёт на RuntimeError при отсутствии BOTIX_API_KEY.
* ``app`` — собранный Flask-инстанс с тестовым клиентом.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("BOTIX_API_KEY", "btx_live_test_dummy_key")
os.environ.setdefault("BOTIX_WEBHOOK_SECRET", "test_secret_value")


@pytest.fixture
def app():
    from app import create_app

    application = create_app()
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def webhook_secret():
    return os.environ["BOTIX_WEBHOOK_SECRET"]
