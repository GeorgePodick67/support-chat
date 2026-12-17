# Чат-бот поддержки (Backend)

Асинхронный REST API для веб-приложения «Чат-бот поддержки» на FastAPI.

## Стек технологий
- Python 3.11+, FastAPI, Uvicorn
- SQLAlchemy (Async) + SQLite + Alembic
- JWT-авторизация + хэширование паролей (bcrypt)
- Pytest + HTTPX для тестирования

## Запуск проекта
1. Перейдите в папку `backend` и активируйте виртуальное окружение:
   `.\venv\Scripts\activate`
2. Установите зависимости:
   `pip install -r requirements.txt`
3. Примените миграции базы данных:
   `alembic upgrade head`
4. Запустите сервер:
   `uvicorn app.main:app --reload`
5. Документация Swagger доступна по адресу: `http://127.0.0`
