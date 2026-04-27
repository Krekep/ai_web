# AI Web Demo

Проект для классификации изображений через веб-интерфейс.

## Что входит в проект

Сервис состоит из двух частей:

- **FastAPI backend** — принимает изображения, запускает модель и сохраняет результаты в PostgreSQL.
- **Streamlit frontend** — даёт простой интерфейс для регистрации, загрузки изображений и просмотра истории предсказаний.

Инфраструктура:

- **PostgreSQL** --- для постоянного состояния.

## Функциональность

- регистрация пользователя;
- создание API key для доступа к API;
- создание сессии для истории предсказаний;
- загрузка изображения через UI;
- классификация изображения с помощью HuggingFace-модели;
- сохранение предсказаний в базе;
- просмотр истории по сессиям;
- healthcheck для API и базы.

## Архитектура

Запросы: `browser -> streamlit ui -> FastAPI -> PostgreSQL`

Сети:
- `frontend_net`: ui, api
- `backend_net`: api, postgres

Постоянные данные лежат в `postgres_data`


## Запуск через Docker

1. Создать .env
```bash
cp .env.example .env
```

2. Поднять проект в docker
```bash
docker compose up --build
```

После запуска:

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- UI: `http://localhost:8501`


## Запуск локально без Docker

### 1. База данных

Нужен запущенный PostgreSQL и корректный `.env`.

### 2. Установка зависимостей

```bash
uv sync
```

### 3. Применение миграций

```bash
uv run alembic upgrade head
```

### 4. Запуск backend

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Запуск frontend

В отдельном терминале:

```bash
cd frontend
uv run streamlit run app.py --server.port=8501 --server.address=0.0.0.0
```

## Покрытые требования

Описаны в `tasks.md`
