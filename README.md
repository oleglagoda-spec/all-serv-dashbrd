# Social Metrics Dashboard

MVP личного сервиса аналитики соцсетей.

Поддерживаемые платформы:
- YouTube
- TikTok
- Instagram

## Текущее состояние

- Данные по умолчанию идут из mock-источника, но архитектура уже подготовлена для real API.
- Добавлен background worker для автосбора метрик (по расписанию).
- Метрики теперь считаются по дневным приростам (`daily_*`) и корректно агрегируются по периодам.
- Есть экспорт отчётов в CSV/PDF.
- Добавлены базовые CI/CD workflow в GitHub Actions.

## Стек

- Frontend: Next.js + TypeScript + Tailwind CSS + Recharts
- Backend: FastAPI + SQLAlchemy + Alembic
- Database: PostgreSQL
- Оркестрация: Docker Compose

## Быстрый старт

1. Скопировать переменные окружения:

```powershell
Copy-Item .env.example .env
```

2. Запустить проект:

```bash
docker compose up --build
```

3. Открыть:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API docs: http://localhost:8000/docs

## Автосбор метрик (worker)

В `docker-compose` добавлен сервис `worker`.

Основные env-параметры:
- `METRICS_SOURCE=mock|auto|real`
- `METRICS_COLLECTOR_INTERVAL_SECONDS=3600`
- `METRICS_COLLECTOR_RUN_ON_START=true`
- `APP_TIMEZONE=Europe/Moscow`

Поведение:
- `mock`: всегда mock-сбор
- `auto`: пробует real API, при ошибке fallback на mock
- `real`: только real API (ошибка, если API недоступен)

## Real API (этап интеграции)

Реально подключён адаптер YouTube (через `YOUTUBE_API_KEY`, channels endpoint).

Файлы адаптеров:
- `backend/app/services/youtube_service.py`
- `backend/app/services/tiktok_service.py`
- `backend/app/services/instagram_service.py`

TikTok/Instagram real adapter пока остаются в статусе `NotImplemented`.

## Экспорт отчётов

Endpoint:
- `GET /api/reports/export`

Параметры:
- `format=csv|pdf`
- `days=1..365`
- `platform=youtube|tiktok|instagram` (опционально)
- `account_ids` (можно передавать несколько)

Пример:
- `/api/reports/export?format=csv&days=7`

## API

- `GET /health`
- `POST /api/accounts`
- `GET /api/accounts`
- `GET /api/accounts/{id}`
- `DELETE /api/accounts/{id}`
- `GET /api/accounts/{id}/metrics`
- `GET /api/dashboard/summary`
- `GET /api/dashboard/charts`
- `GET /api/reports/export`

## CI/CD

GitHub Actions:
- `.github/workflows/ci.yml`:
  - backend compile check
  - frontend build
  - docker compose build
- `.github/workflows/cd.yml`:
  - manual publish frontend/backend images в GHCR