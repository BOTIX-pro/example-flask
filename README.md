# example-flask — пример интеграции BOTIX SDK в Flask

Минимальный пример Flask-приложения, которое принимает webhook от [BOTIX](https://botix.pro) и отправляет сообщения через [Public API](https://api.botix.pro) с помощью официального SDK [`botix`](https://pypi.org/project/botix/).

[![tests](https://github.com/BOTIX-pro/example-flask/actions/workflows/test.yml/badge.svg)](https://github.com/BOTIX-pro/example-flask/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Что это

BOTIX — облачная SaaS-платформа визуального конструктора чат-ботов и AI-ассистентов (Telegram, WhatsApp, ВКонтакте, виджет на сайте). Этот репозиторий показывает, как встроить BOTIX в **синхронный Flask 3.x**:

- приём входящего `webhook` от BOTIX с верификацией HMAC-подписи и replay-защитой;
- отправка исходящего сообщения из веб-формы через SDK;
- pytest-тесты на оба сценария + CI на Python 3.9–3.12.

## Требования

- **Python ≥ 3.9** (тестируется на 3.9 / 3.10 / 3.11 / 3.12)
- **Flask 3.x** (зависимость подтягивается автоматически)
- Аккаунт в BOTIX и API-ключ из кабинета

## Установка

```bash
git clone https://github.com/BOTIX-pro/example-flask.git
cd example-flask

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## Конфигурация

```bash
cp .env.example .env
```

Откройте `.env` и заполните:

| Переменная | Где взять |
|------------|-----------|
| `BOTIX_API_KEY` | Кабинет BOTIX → «Настройки → API-ключи» → «Создать ключ». Показывается **один раз** — сохраните. |
| `BOTIX_WEBHOOK_SECRET` | Возвращается полем `secret` в ответе `client.webhooks.create(url=..., events=[...])`. Тоже один раз. |
| `PORT` | Опционально, по умолчанию 5000. |

## Запуск

```bash
python run.py
```

Откройте http://localhost:5000/send — форма отправки сообщения.

Webhook принимается на http://localhost:5000/webhook/botix. Для теста с продакшен-BOTIX пробросьте порт через [ngrok](https://ngrok.com/):

```bash
ngrok http 5000
```

Возьмите HTTPS-адрес от ngrok и зарегистрируйте подписку:

```python
import botix

client = botix.Client("btx_live_...")
result = client.webhooks.create(
    url="https://<ваш-ngrok-id>.ngrok.io/webhook/botix",
    events=["message.created", "contact.created"],
)
print("Сохраните secret:", result.data.secret)
```

## Тесты

```bash
pip install -r requirements-dev.txt
pytest -v
```

Покрываются: валидная подпись, невалидная подпись, пропавший заголовок, устаревший timestamp, пустое тело, битый JSON, инициализация SDK-клиента, валидация формы `/send`.

## Деплой

### gunicorn + nginx

```bash
pip install gunicorn
gunicorn --bind 127.0.0.1:8000 --workers 3 'app:create_app()'
```

nginx-конфиг:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "app:create_app()"]
```

## Альтернатива: FastAPI

Если стек проекта — FastAPI, изменения минимальны:

- `Flask` → `FastAPI`, `Blueprint` → `APIRouter`;
- синхронные функции-обработчики → `async def`;
- тестирование — `httpx.AsyncClient` вместо `pytest-flask`;
- логика `botix.verify_webhook(...)` идентична — она не зависит от фреймворка.

Шаблон обработчика на FastAPI:

```python
from fastapi import APIRouter, Request, HTTPException
import botix, os

router = APIRouter()

@router.post("/webhook/botix")
async def receive(request: Request):
    raw_body = await request.body()
    signature = request.headers.get("X-Botix-Signature", "")
    if not botix.verify_webhook(raw_body, signature, os.environ["BOTIX_WEBHOOK_SECRET"]):
        raise HTTPException(401, "Invalid signature")
    return {"received": True}
```

## Документация BOTIX

- Публичный API: https://api.botix.pro
- SDK на PyPI: https://pypi.org/project/botix/
- Исходники SDK: https://github.com/BOTIX-pro/sdk-python
- Платформа: https://botix.pro

## Лицензия

MIT — см. [LICENSE](LICENSE).
