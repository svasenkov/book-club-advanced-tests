# book-club-advanced-tests

UI-автотесты для приложения «Книжный клуб» ([qa-guru/book-club-advanced](https://github.com/qa-guru/book-club-advanced)) на Python + pytest-playwright.

## Стек

- Python 3.12 + Poetry
- pytest-playwright (Chromium)
- allure-pytest — отчёты со скриншотами и видео
- mimesis + python-slugify — тестовые данные
- httpx-клиенты по OpenAPI-схеме — чистка данных и регистрация пользователей через API

## Установка

```bash
poetry install
poetry run playwright install chromium
pre-commit install
```

## Запуск

Приложение должно быть доступно: локально `docker compose up -d` из репозитория приложения или задеплоенный стенд.

```bash
# все тесты против локального стенда (по умолчанию http://localhost)
poetry run pytest

# против задеплоенного стенда
BASE_URL=https://book-club-advanced.qa.guru \
API_BASE_URL=https://book-club-advanced.qa.guru \
AUTHENTIK_URL=https://auth.book-club-advanced.qa.guru \
poetry run pytest

# один тест
poetry run pytest tests/test_add_book.py::TestAddBookSuccess::test_add_book_success

# параллельно
poetry run pytest -n 4
```

## Переменные окружения

| Переменная | По умолчанию | Назначение |
|-----------|--------------|------------|
| `BASE_URL` | `http://localhost` | URL фронтенда |
| `API_BASE_URL` | `http://localhost:8000` | URL backend API |
| `AUTHENTIK_URL` | `http://localhost:9000` | URL authentik (регистрация тестовых пользователей) |
| `AUTHENTIK_TOKEN` | `book-club-dev-token` | API-токен authentik для удаления пользователей (опционально: без него зачистка молча пропускается) |

## Проверки

```bash
poetry run pre-commit run --all-files
```
