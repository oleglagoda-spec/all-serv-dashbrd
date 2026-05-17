# Social Metrics Dashboard

MVP личного сервиса аналитики соцсетей с mock-данными.

Поддерживаемые платформы:
- YouTube
- TikTok
- Instagram

На текущем этапе реальные API платформ **не подключены**. При добавлении аккаунта backend генерирует реалистичные mock snapshots за последние 7 дней.

Архитектура подготовлена для будущего подключения:
- `backend/app/services/youtube_service.py`
- `backend/app/services/tiktok_service.py`
- `backend/app/services/instagram_service.py`

## Стек

- Frontend: Next.js + TypeScript + Tailwind CSS + Recharts
- Backend: FastAPI + SQLAlchemy + Alembic
- Database: PostgreSQL
- Запуск: Docker Compose

## Быстрый старт

1. Скопировать переменные окружения:

```bash
cp .env.example .env
```

Для Windows PowerShell:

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

## Что реализовано

- Добавление аккаунта по URL с авто-определением платформы.
- Валидация и понятные ошибки:
  - `Empty URL`
  - `Invalid URL`
  - `Unsupported platform`
  - `Account already exists`
- Хранение аккаунтов и снимков метрик в PostgreSQL.
- Dashboard с карточками метрик, графиками и platform summary.
- Отдельные страницы аналитики по платформам.
- Страница управления аккаунтами с фильтром и удалением.
- Dark UI с sidebar и responsive layout.

## API

- `GET /health`
- `POST /api/accounts`
- `GET /api/accounts`
- `GET /api/accounts?platform={youtube|tiktok|instagram}`
- `GET /api/accounts/{id}`
- `DELETE /api/accounts/{id}`
- `GET /api/accounts/{id}/metrics`
- `GET /api/dashboard/summary`
- `GET /api/dashboard/summary?platform={youtube|tiktok|instagram}`
- `GET /api/dashboard/charts`
- `GET /api/dashboard/charts?platform={youtube|tiktok|instagram}`
