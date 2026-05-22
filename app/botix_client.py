"""Singleton BOTIX SDK client.

Импортируется обоими blueprint'ами. ``.env`` подгружается один раз; если
``BOTIX_API_KEY`` не задан — поднимаем RuntimeError на старте, чтобы упасть
рано, а не на первом запросе.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv

import botix

load_dotenv()

_API_KEY = os.environ.get("BOTIX_API_KEY")
if not _API_KEY:
    raise RuntimeError(
        "BOTIX_API_KEY не задан в .env. Скопируйте .env.example в .env и "
        "вставьте ключ из кабинета BOTIX → «Настройки → API-ключи»."
    )

client: botix.Client = botix.Client(_API_KEY)
