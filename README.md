# Coworking Management System

Backend API для управления коворкинг-пространствами на FastAPI.

## Требования

- Python 3.10+
- pip

## Установка

```bash
pip install -r requirements.txt
```

## Запуск через Uvicorn

### Основной способ (из корня проекта)

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### С указанием файла приложения

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Параметры запуска

| Параметр | Описание | По умолчанию |
|----------|----------|--------------|
| `--host` | IP-адрес для прослушивания | `127.0.0.1` |
| `--port` | Порт для прослушивания | `8000` |
| `--reload` | Автоперезагрузка при изменении кода | выкл |
| `--workers` | Количество рабочих процессов | `1` |

## Доступ к API

После запуска:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Аутентификация

1. Вызовите `POST /auth/register` для создания аккаунта
2. Вызовите `POST /auth/login` для получения JWT токена
3. Нажмите кнопку **Authorize** (🔒) в Swagger UI
4. Вставьте токен в поле **HTTPBearer**

## Тесты

```bash
pytest
```